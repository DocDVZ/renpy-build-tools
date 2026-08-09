---
name: renpy-di
description: Guidelines and architectural rules for Dependency Injection (DI), Spring-like Stereotypes, Autoscan Context Container, and EventBus in Ren'Py projects. Use when creating or refactoring managed components, services, repositories, post-construct lifecycle hooks, or event listeners.
---

# Ren'Py Dependency Injection (DI) & EventBus Skill

Use this skill when creating, modifying, or refactoring managed components, business services, repositories, lifecycle hooks, or event listeners within the Ren'Py project.

---

## 1. Architectural Overview

The DI and EventBus infrastructure resides in `game/scripts/di/`:

```text
game/scripts/di/
├── context_registry.py     # Container core (@component, @service, @repository, @post_construct, @event_listener, BaseComponent, autoscan)
├── event_bus.py            # EventBus (@service) with register_listener & emit_event
├── di.rpy                   # python early: imports & init python: callback hooks
└── configurations/
    └── services.rpy         # Service & Repository bean declarations (default service = Service())
```

---

## 2. Core Concepts & Stereotypes

### 2.1 Managed Stereotypes
Decorate Python classes to register them as managed context beans:

- **`@service`**: Business logic & lifecycle service (e.g., `GameLifecycleService`, `AuctionService`, `CombatService`).
- **`@repository`**: Data access & state container repository (e.g., `PlayerRepository`, `InventoryManager`).
- **`@component`**: General-purpose managed context component.

### 2.2 Base Class Requirement
All managed beans must inherit from `BaseComponent` (which inherits from `renpy.store.object`) so that Ren'Py manages mutations for save slots and rollbacks:

```python
from scripts.di.context_registry import service, BaseComponent, post_construct, event_listener

@service
class GameLifecycleService(BaseComponent):
    """Business service controlling core game lifecycle events."""
    pass
```

---

## 3. Declarative Lifecycle Hooks & Events

### 3.1 `@post_construct`
Executes automatically after bean instantiation during container autoscan. Guaranteed to run once per instance lifecycle (tracked via `_post_constructed` flag):

```python
@service
class AuctionService(BaseComponent):

    @post_construct
    def initialize_service(self) -> None:
        """Executed automatically after default instantiation."""
        pass
```

### 3.2 `@event_listener(event_name, priority)`
Declaratively wires method callbacks to the global `EventBus`. Callbacks are sorted descending by `priority` (higher priority runs first):

```python
@service
class GameLifecycleService(BaseComponent):

    @event_listener("new_game", priority=100)
    def setup_initial_state(self) -> None:
        """Executed on New Game event."""
        pass

    @event_listener("time_advance", priority=80)
    def update_ongoing_tasks_progress(self) -> None:
        """Executed when game time advances."""
        pass
```

---

## 4. EventBus Publication & Subscription

### 4.1 Subscribing to Events
- **Declarative:** Decorate component method with `@event_listener("event_name", priority=0)`.
- **Imperative:** Call `store.event_bus.register_listener("event_name", callback, priority=0)`.

### 4.2 Emitting Events
Emit events from anywhere in Python code or Ren'Py labels using `store.event_bus.emit_event()`:

```python
# Emit event with payload
store.event_bus.emit_event("boss_defeated", event_data={"boss_id": "dragon", "killer": "Player"})
```

From Ren'Py script:
```renpy
label victory_scene:
    $ event_bus.emit_event("boss_defeated", "Dragon")
    "The boss has been defeated!"
```

### 4.3 Standard Engine Events
- **`"new_game"`**: Emitted on campaign startup via `store.event_bus.emit_event("new_game")`.
- **`"time_advance"`**: Emitted on turn advancement by `TimeSystem.advance_time()`.
- **`"new_day"`**: Emitted on day boundary transitions by `TimeSystem.advance_time()`.

---

## 5. Development Rules & Guidelines

1. **Bean Declarations:** Always declare global bean instances using `default` inside configuration `.rpy` files (e.g. `default game_service = GameService()`). Never initialize stateful beans in `init python:` blocks.
2. **No Manual Listener Registration:** Avoid writing imperative listener registration in `init 2 python:` blocks; use `@event_listener` annotations.
3. **Idempotency:** Autoscan resets event listener registries before scanning on New Game and Load Game (`config.start_callbacks` / `config.after_load_callbacks`), preventing duplicate callback execution.
4. **Proxy Safety:** `auto_scan_and_wire_context()` checks `type(obj)` and `BaseComponent` inheritance before attribute inspection to safely ignore Ren'Py internal proxies like `store.style`.
