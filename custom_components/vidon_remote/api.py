"""TCP 33080 client for VIDON players (protocol V8.1).

The player answers information requests with ``NOTIFY,...,END`` frames and
pushes 2.4G remote shortcut keys as ``CUSTOMKEY,KEYn,END``. A single long-lived
connection is reused for all commands and for receiving push frames.
"""
from __future__ import annotations

import asyncio
import contextlib
import logging
from collections.abc import Callable

from .const import (
    DEFAULT_PORT,
    DEFAULT_TIMEOUT,
    DISPLAY_CODES,
    KEY_COMMANDS,
    RATIO_CODES,
)

_LOGGER = logging.getLogger(__name__)
_TERMINATOR = b",END"


class VidonConnectionError(Exception):
    """Raised when the player cannot be reached."""


class VidonCommandError(Exception):
    """Raised when a command cannot be translated or sent."""


def translate_command(
    command: str, extra_commands: dict[str, str] | None = None
) -> str | None:
    """Translate a HA command name into the exact TCP payload.

    Besides the fixed key table, these forms are supported (shared by the
    remote, button and media_player platforms):

    ``RAW:<payload>``        send the payload verbatim
    ``ratio:<name|code>``    ``RATIOPLAY,<code>,END``
    ``display:<name|code>``  ``CHECKDISPLAY,<code>,END``
    ``notify:<text>``        ``NOTIFYMSG,<text>,END``
    ``play:<path>``          ``PLAY,<path>,END``
    ``seek:<seconds>``       ``SEEKPLAY,<seconds>,END``
    ``chapter:<number>``     ``CHAPTERPLAY,<number>,END``
    """
    if not isinstance(command, str):
        return None
    cmd = command.strip()
    if not cmd:
        return None
    lower = cmd.lower()

    if cmd.startswith("RAW:"):
        return cmd[4:].strip() or None

    if lower.startswith(("ratio:", "display:", "notify:", "play:", "seek:", "chapter:")):
        prefix, value = cmd.split(":", 1)
        value = value.strip()
        kind = prefix.lower()
        if not value:
            return None
        if kind == "ratio":
            code = RATIO_CODES.get(value, value)
            return f"RATIOPLAY,{code},END" if code.isdigit() else None
        if kind == "display":
            code = DISPLAY_CODES.get(value, value)
            return f"CHECKDISPLAY,{code},END" if code.isdigit() else None
        if kind in ("seek", "chapter"):
            return f"{'SEEKPLAY' if kind == 'seek' else 'CHAPTERPLAY'},{value},END" if value.isdigit() else None
        if kind == "play":
            return f"PLAY,{value},END"
        return f"NOTIFYMSG,{value},END"

    return KEY_COMMANDS.get(lower) or (extra_commands or {}).get(lower)


class VidonClient:
    """Reusable async TCP client with response matching and push listener."""

    def __init__(
        self, host: str, port: int = DEFAULT_PORT, timeout: float = DEFAULT_TIMEOUT
    ) -> None:
        self.host = host
        self.port = port
        self.timeout = timeout
        self.last_error: str | None = None
        self._reader: asyncio.StreamReader | None = None
        self._writer: asyncio.StreamWriter | None = None
        self._connect_lock = asyncio.Lock()
        self._write_lock = asyncio.Lock()
        self._listen_task: asyncio.Task | None = None
        self._buffer = bytearray()
        self._waiters: list[tuple[tuple[str, ...], asyncio.Future]] = []
        self._push_listeners: list[Callable[[str], None]] = []
        self._closed = False

    @property
    def connected(self) -> bool:
        """Return whether the socket is currently usable."""
        return self._writer is not None and not self._writer.is_closing()

    def add_push_listener(self, callback: Callable[[str], None]) -> None:
        """Register a callback for unsolicited player messages."""
        if callback not in self._push_listeners:
            self._push_listeners.append(callback)

    def remove_push_listener(self, callback: Callable[[str], None]) -> None:
        """Remove a previously registered push callback."""
        if callback in self._push_listeners:
            self._push_listeners.remove(callback)

    async def async_connect(self) -> None:
        """Open the connection if needed, otherwise reuse the existing one."""
        if self.connected:
            return
        async with self._connect_lock:
            if self.connected:
                return
            try:
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(self.host, self.port), timeout=self.timeout
                )
            except (OSError, asyncio.TimeoutError) as err:
                self.last_error = str(err)
                raise VidonConnectionError(
                    f"Cannot connect to {self.host}:{self.port}: {err}"
                ) from err
            self._reader = reader
            self._writer = writer
            self._buffer.clear()
            self.last_error = None
            if self._listen_task is None or self._listen_task.done():
                self._listen_task = asyncio.create_task(self._listen())

    async def _listen(self) -> None:
        """Read frames and dispatch them to waiters and push listeners."""
        reader = self._reader
        writer = self._writer
        try:
            while reader is not None and not self._closed:
                chunk = await reader.read(4096)
                if not chunk:
                    break
                self._buffer.extend(chunk)
                while (idx := self._buffer.find(_TERMINATOR)) >= 0:
                    end = idx + len(_TERMINATOR)
                    raw = bytes(self._buffer[:end])
                    del self._buffer[:end]
                    message = raw.decode("utf-8", errors="replace").strip()
                    if message:
                        self._dispatch(message)
        except asyncio.CancelledError:
            raise
        except OSError as err:
            self.last_error = str(err)
            _LOGGER.debug("VIDON connection read ended: %s", err)
        finally:
            self._mark_disconnected(writer)

    def _dispatch(self, message: str) -> None:
        for matches, future in list(self._waiters):
            if not future.done() and any(match in message for match in matches):
                future.set_result(message)
        for callback in list(self._push_listeners):
            try:
                callback(message)
            except Exception:  # noqa: BLE001 - a bad listener must not kill the reader
                _LOGGER.exception("VIDON push listener failed")

    def _mark_disconnected(self, writer: asyncio.StreamWriter | None = None) -> None:
        # Only tear down state belonging to this connection; a newer one may
        # already have been established while this listener was winding down.
        if writer is not None and self._writer is not writer:
            return
        # Do not cancel pending futures: the caller owns the task and
        # asyncio.wait_for will time out cleanly. Next send reconnects.
        self._reader = None
        self._writer = None
        self._buffer.clear()
        self._waiters.clear()

    async def async_send(
        self,
        payload: str,
        *,
        expect: tuple[str, ...] | None = None,
        timeout: float | None = None,
    ) -> str | None:
        """Send one payload; optionally wait for a matching response frame.

        Returns the response frame when ``expect`` is given and received,
        otherwise ``None``. A missing response is not treated as a failed write.
        """
        try:
            await self.async_connect()
        except VidonConnectionError as err:
            raise VidonCommandError(str(err)) from err
        loop = asyncio.get_running_loop()
        future: asyncio.Future | None = None
        waiter: tuple[tuple[str, ...], asyncio.Future] | None = None
        if expect:
            future = loop.create_future()
            waiter = (expect, future)
            self._waiters.append(waiter)
        try:
            async with self._write_lock:
                writer = self._writer
                if writer is None or writer.is_closing():
                    raise VidonConnectionError("Connection to VIDON player was lost")
                writer.write(payload.encode("utf-8"))
                await asyncio.wait_for(writer.drain(), timeout=self.timeout)
            if future is None:
                return None
            try:
                return await asyncio.wait_for(future, timeout=timeout or self.timeout)
            except asyncio.TimeoutError:
                self.last_error = f"No response to {payload}"
                _LOGGER.debug("VIDON: no response to %s", payload)
                return None
        except (OSError, asyncio.TimeoutError) as err:
            self.last_error = str(err)
            raise VidonCommandError(f"Failed to send {payload}: {err}") from err
        finally:
            if waiter is not None and waiter in self._waiters:
                self._waiters.remove(waiter)

    async def async_send_command(
        self, command: str, extra_commands: dict[str, str] | None = None
    ) -> None:
        """Translate a HA command name and send it, raising on unknown names."""
        payload = translate_command(command, extra_commands)
        if payload is None:
            raise VidonCommandError(f"Unknown VIDON command: {command}")
        try:
            await self.async_send(payload)
        except VidonConnectionError as err:
            raise VidonCommandError(str(err)) from err

    async def async_switch_target(self, host: str, port: int) -> None:
        """Point this client at another player without recreating entities.

        The listener task is cancelled before the address changes so that its
        teardown cannot clear state belonging to the freshly opened socket.
        """
        if (host, port) == (self.host, self.port):
            return
        writer, self._writer = self._writer, None
        task, self._listen_task = self._listen_task, None
        if task is not None:
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await task
        self._reader = None
        self._buffer.clear()
        self._waiters.clear()
        if writer is not None:
            writer.close()
            with contextlib.suppress(OSError):
                await writer.wait_closed()
        self.host = host
        self.port = port
        self.last_error = None
        await self.async_connect()

    async def async_close(self) -> None:
        """Close the socket and stop the listener task."""
        self._closed = True
        writer = self._writer
        self._writer = None
        self._reader = None
        task, self._listen_task = self._listen_task, None
        if task is not None:
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await task
        self._buffer.clear()
        self._waiters.clear()
        if writer is not None:
            writer.close()
            with contextlib.suppress(OSError):
                await writer.wait_closed()
