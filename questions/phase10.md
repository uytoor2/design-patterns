
## A. Pattern

1. State the intent of Command in plain language. What does it mean to **objectify a request**, and what can you do with that object that you cannot do with a bare `actuator.start()` call (queue, audit, undo, history)?

> [!NOTE]
> **_Your Answer_**
>
> _(Command turns a request or action into a standalone object. Objectifying a request means wrapping the action name, target device, and settings inside a small class instead of just calling a function directly. With a command object, you can save it in a history table, put it in a queue for later, check rules before running it, and even undo it later, which a simple actuator start call cannot do.)_

2. Name the participants (**command**, **receiver**, **invoker**, **client**). Who creates the command, who triggers `execute()`, and who actually changes actuator/hardware state?

> [!NOTE]
> **_Your Answer_**
>
> _(The participants are command, receiver, invoker, and client. The client or service creates the command object from the incoming request. The invoker triggers the execute method on the command. The receiver, which is the actuator port adapter, actually talks to the hardware and changes the actuator state.)_

3. If a command supports undo, when must it capture the data needed to reverse the action? Why is “capture **before** mutate” critical?

> [!NOTE]
> **_Your Answer_**
>
> _(It must capture the old state and settings right before running the action. Capturing before mutating is critical because once the hardware changes, the old value is overwritten and lost forever, so without saving it first you would not know what value to restore.)_

## B. This phase of the application

4. Which command types did you implement (for example `start_pump`, `stop_pump`, `set_light_level`)? Why does the HTTP handler create a command and pass it to an **invoker** (or application service) instead of calling the actuator adapter from the router?

> [!NOTE]
> **_Your Answer_**
>
> _(We implemented start pump, stop pump, and set light level commands. The HTTP handler passes the command to the service and invoker so the web router stays clean and simple, keeping safety checks, state updates, and audit logging out of the web layer.)_

5. Walk through the execute path: (1) consult State / `allowed_commands`, (2) if illegal → **rejected**, (3) if legal → decorated `apply`, update `actuator_states`, log **success** or **failed**. Why must a rejected command **not** change actuator state and **not** reach inner `apply`?

> [!NOTE]
> **_Your Answer_**
>
> _(First, the service checks the current actuator state and its allowed commands list. Second, if the command is not in that list, it saves a rejected row and stops. Third, if it is allowed, it runs apply through the decorated port, updates actuator states in the database, and logs success or failed. A rejected command must not reach apply or change state because running an illegal action on hardware can break equipment or cause unsafe conditions.)_

6. Distinguish **`rejected`** vs **`failed`** vs **`success`** in `command_log`. Give one greenhouse example of each. Why is “illegal in this state” not the same as “policy or adapter error after the command was accepted”?

> [!NOTE]
> **_Your Answer_**
>
> _(Rejected means the command was blocked before running because the device state did not allow it, like clicking stop pump when the pump is already idle. Failed means the command was allowed to start, but a safety policy or hardware adapter threw an error while running, like max run time stopping a pump that ran over thirty minutes. Success means the command passed all checks and finished cleanly, like starting an idle pump. Being illegal in a state happens before execution even starts, whereas a policy or adapter error happens during execution after the command was already accepted.)_

7. Why is `command_log` a **different** table from Phase 9 `actuator_execution_log`? What concern does each log record (operator intent vs policy/adapter attempt)?

> [!NOTE]
> **_Your Answer_**
>
> _(They are separate tables because they track two different layers of the system. Command log records the high level operator intent, including commands that were rejected by state rules before touching the port. Actuator execution log records low level attempts at the hardware port, tracking which safety decorators ran and whether the adapter succeeded.)_

## C. Compare, contrast, and scenarios

8. Contrast Command with **Strategy**. Strategy is an interchangeable **algorithm** (decide / quote). Command is a **side-effectful request** with history. How do they cooperate in this app (Phase 6 recommends; Phase 10 executes)?

> [!NOTE]
> **_Your Answer_**
>
> _(Strategy is a pure calculation that looks at moisture numbers and decides what should happen, without touching any hardware. Command is an action request that actually changes real device states and leaves an audit trail. In this app, Phase 6 Strategy analyzes the greenhouse and recommends irrigating, and Phase 10 Command takes that decision and safely executes start pump on the hardware.)_

9. Contrast Command with **State**. Who **triggers** the action, and who **decides whether it is legal**? Why must commands not bypass state guards?

> [!NOTE]
> **_Your Answer_**
>
> _(Command triggers and carries out the action request, while State decides whether that action is legal right now based on the device lifecycle. Commands must never bypass state guards because skipping those checks lets users force dangerous transitions, like putting a running pump straight into maintenance mode.)_

10. The controls UI should disable actions that are not in `allowed_commands`. Why must the **backend** still reject illegal commands even if the UI is correct? What happens if a classmate’s command calls the raw adapter and skips State and Decorator?

> [!NOTE]
> **_Your Answer_**
>
> _(The backend must still reject illegal commands because anyone can send direct API requests using curl or scripts, bypassing the React buttons completely. If a command calls the raw adapter and skips State and Decorator, the system loses all safety guards, skips max run time limits, and leaves no audit logs in the database.)_