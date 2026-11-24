# Observer Pattern

## What Problem Did We Have
When a sensor reads low moisture, a command fails, or an actuator enters an error state, the dashboard needs to show an alert. If our reading code, command code, and state code all talked directly to the alerts database table, everything would become tightly tied together and messy.

## How Did Observer Fix It
We made an event bus in our domain layer where parts of the app can announce events without knowing who is listening. When a reading is saved, a command fails, or an actuator state changes, the service simply publishes an event to the bus. Separate subscriber classes listen for those events, check the rules, and save the alerts into the database.

## Key Design Details
- **Clean Separation.** Publishers like reading ingest, command service, and state service never import the alert repository. They only publish domain events like reading created, command failed, or actuator state changed.
- **Moisture Rule.** The moisture threshold subscriber listens for reading created events when tracking is enabled. If moisture drops below the zone low limit, it publishes a threshold crossed event.
- **Alert Saving.** The alert persistence subscriber listens for threshold crossed, command failed, and error state events, and saves active rows into the alerts table.
- **Ready for Live Updates.** Saving an alert also publishes an alert created event on the same bus. Right now the web page checks the alerts API every five seconds, and in Phase 12 a WebSocket will listen to that same bus to push live updates immediately.