# Phase 11 — Observer questions

## A. Pattern

1. State the intent of Observer in plain language. What is a **one-to-many** dependency here, and why must the subject notify dependents **without** knowing their concrete classes?

> [!NOTE]
> ***Your Answer***
>
> Observer lets one part of the app announce that something happened so many other parts can react automatically. A one to many dependency means one event like a new sensor reading can trigger several listeners at once, like a threshold checker and an alert saver. The subject notifies dependents without knowing their exact classes so you can add or remove listeners later without editing the sender code.

2. Name the participants (**subject / event bus**, **observer / subscriber**, **concrete observers**, **event**, **publisher**). What does **subscribe** / **unsubscribe** / **publish** (or **notify**) each do? This example’s `EventBus` implements `subscribe` and `publish` only.

> [!NOTE]
> ***Your Answer***
>
> The participants are the event bus, subscribers, concrete observers, events, and publishers. Subscribe registers a listener function for a specific event type, unsubscribe removes a listener so it stops getting updates, and publish sends an event out to every registered listener for that event type.

3. When should you use Observer, and when should you skip it (only one listener forever; or you need a strict multi-step workflow with guaranteed order)?

> [!NOTE]
> ***Your Answer***
>
> You use Observer when multiple independent parts of the system need to react to the same event without being tightly connected. You skip it if there is only ever one fixed target to call, or if you need a strict step by step workflow where one step depends on the exact result of the previous step.

## B. This phase of the application

4. Give at least two **domain events** you publish in this lab, including `reading.created` (only when `tracking_enabled` is true), a threshold-crossed event, command-failed, and `ActuatorStateChanged`. The persistence subscriber stores `state.changed` only when that state is `error`. Who publishes `reading.created`, and why do a manual read, the simulation sampler, and MQTT translation share that one ingest publish? Why must a publisher **not** import the alerts repository or the UI?

> [!NOTE]
> ***Your Answer***
>
> We publish reading created, threshold crossed, command failed, and actuator state changed events. Reading ingest publishes reading created, and manual reads, the sampler, and MQTT all share that same ingest path so tracking rules and event publishing happen in one single place without duplicating code. Publishers must not import the alerts repository or UI so business services stay clean and do not depend on alert storage or web screens.

5. What does `AlertPersistenceSubscriber` (or your equivalent) do when it handles an event? Name the three stored rows: `threshold.crossed` / `warning` / `Moisture below zone low`, `command.failed` / `warning` / the failure message, and `state.changed` / `critical` / `Actuator entered error`. Why do alerts live in the `alerts` table so the event feed still shows them after a **refresh**?

> [!NOTE]
> ***Your Answer***
>
> Alert persistence subscriber listens for specific events and saves a new row into the alerts table. It stores threshold crossed as warning with message Moisture below zone low, command failed as warning with the error text, and state changed as critical with message Actuator entered error. Alerts live in the database table so they survive page refreshes and server restarts instead of disappearing from memory.

6. The dashboard Event feed **polls** `GET /api/alerts` every 5 seconds in this phase. `services/realtime.ts` is only a **stub**. Why is full WebSocket **not** required in this phase? What should Phase 12 plug into so you do **not** re-implement pub/sub inside socket handlers? Phase 12 subscribes a dashboard socket to this same bus, and the example publishes `AlertCreated` after each insert for that socket.

> [!NOTE]
> ***Your Answer***
>
> Full WebSocket is not needed here because Phase 11 focuses on building the internal event bus and alert saving first. Phase 12 will plug directly into the existing event bus by listening for alert created events, so we do not have to build a second pub sub system inside the WebSocket code.

7. Describe the must-demo path: a **tracked** low-moisture reading leads to an alert row that appears in the feed after poll. Which objects collaborate (reading pipeline → bus → subscriber → API → UI), and which object must **not** write the alert directly? What is stored, and what is not published, when `tracking_enabled` is false?

> [!NOTE]
> ***Your Answer***
>
> First, reading ingest saves the reading and publishes reading created to the event bus. Next, moisture threshold subscriber checks the low limit and publishes threshold crossed, and alert persistence subscriber saves the alert row through the alert repository. Then the alerts API serves the row and the React event feed displays it on the next five second poll. Reading ingest must not write the alert directly. When tracking enabled is false, the sensor reading is still saved in the readings table, but reading created is not published to the bus.

## C. Compare, contrast, and scenarios

8. Contrast Observer with **Facade**. Facade simplifies **calling into** a subsystem. Observer **fans out** notifications after something happened. How do both appear in this greenhouse (Phase 7 overview vs this phase)?

> [!NOTE]
> ***Your Answer***
>
> Facade pulls data together when you ask for a summary, like Phase 7 overview combining zones, readings, and strategies into one API response. Observer pushes notifications out after an action occurs, like Phase 11 announcing a low moisture reading so subscribers can save alerts automatically.

9. Contrast Observer with **Command**. Command captures **intent to act**. Observer propagates **outcomes**. How can `execute()` publish an event without the command class knowing who persists alerts?

> [!NOTE]
> ***Your Answer***
>
> Command wraps a user request to change hardware, while Observer shares the result after something happens. The command service simply hands a command failed event to the event bus when an error occurs, without knowing or caring which subscriber saves it to the alerts table.

10. One subscriber throws during `notify` / `publish` and aborts the loop, so later subscribers never run. Why is that a trap? What should the bus do so a failing alert writer does not block metrics (or later WebSocket) subscribers?

> [!NOTE]
> ***Your Answer***
>
> If one broken listener crashes the loop, important listeners like metrics or live WebSocket updates never get notified. The event bus should wrap each handler call in a try and except block so one failing subscriber logs an error without stopping the remaining subscribers from running.