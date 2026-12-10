# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

`riscos_toolbox` is a Python library for writing RISC OS Toolbox applications. It targets RISC OS's `swi` Python module, which only exists on RISC OS. `demo/` holds example apps (`!Hyper`, `!MsgDemo`).

## Commands

- Run all tests: `./runtest.sh` (i.e. `python3 -m unittest discover -s test -t .`)
- Single test: `./runtest.sh test.test_dispatcher.SomeClass.test_name` (extra args pass through to unittest)
- Lint: `./flake8.sh` (config in `setup.cfg`: max line length 100, E221/E227/F405 ignored). CI hard-fails only on `E9,F63,F7,F82`; other flake8 output is advisory. CI runs Python 3.8 and 3.10.

## Testing off-RISC OS

Tests must `import test.fakeswi` **before** importing `riscos_toolbox`. It injects a stub `swi` module into `sys.modules`, and the package imports `swi` at import time.

## Architecture

- `riscos_toolbox/__init__.py` re-exports `_types`, `_consts`, `base` and `events` via star imports (legacy API). It also holds the main loop `run()`, `initialise()` (calls `Toolbox_Initialise` with the handler-derived message and event lists), `report_exception` and throwback support.
- `application.py`: `Application` is the root `EventHandler`. It derives the Wimp poll mask from the registered wimp events, so only events that have handlers are polled for.
- `base.py`: `Object`, plus a registry mapping toolbox object ids to Python instances. The registry is filled on `Toolbox_ObjectAutoCreated` and cleared on `ObjectDeleted`, both of which `run()` handles itself. `Object.create(obj_class, name, id)` picks the Python subclass.
- `objects/` and `gadgets/` have one module per Toolbox object or gadget class. `mixins/` has reusable behaviour (saveas, data_transfer, window, printing) to combine into user classes.
- `wimp_events/` and `user_messages/` define typed event and message classes. `_consts.py` and the top-level `toolbox_types.py` are largely generated or constant tables.
- `events.py` is the core. Read its header comment before changing dispatch. In outline:
  - Handlers are registered with the `@toolbox_handler`, wimp-event and message decorators, on classes derived from `EventHandler` (`Object`, `Application`).
  - A toolbox event is offered to the **self, then parent, then ancestor** object, then the `Application`. At each level a component-specific handler wins, otherwise the "all components" handler is used.
  - Dispatch stops at the first handler that does **not** return `False`. A handler that returns nothing therefore ends dispatch.
  - Handlers are given either a typed `Event` class instance, built with `from_poll_block` from a ctypes `Structure`, or the raw poll block when registered by integer id.
  - `UserMessage.send`, `broadcast` and `reply` support reply callbacks keyed on `your_ref`. The callback receives `None` on timeout and is then removed.
- Exceptions raised inside the poll loop go to `report_exception`, which shows `Wimp_ReportError` and optionally sends DDEUtils throwback.
