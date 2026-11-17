# Command Pattern — Actuator Controls and History

## What Problem Did We Have?
When someone clicks a button to start a pump or turn on a light, the system needs to check if the action is safe, run the action, and save a history record. If the web router talks directly to the hardware port, all those rules get mixed together and become messy.

## How Did Command Fix It?
We turned every action into its own small object, like start pump, stop pump, and set light level. The web router passes the request to a helper called the invoker, and the application service runs all the checks in order before touching the hardware.

## Key Design Details
- **No Giant If Blocks:** A simple dictionary maps the command name to the right command class.
- **State Guard First:** Before running any command, we check allowed commands from the actuator state. If it is not allowed, we stop right away, save a rejected row in command log, and leave the device state alone.
- **Uses Decorated Port:** Valid commands pass through our logging and max run time wrappers from Phase 9, so safety limits still protect the device.
- **Full Audit History:** Every attempt is saved in command log as success, failed, or rejected so the dashboard history table always shows what happened.