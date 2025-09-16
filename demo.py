import os
import sys
import optparse
import time
from sumolib import checkBinary
import traci

def get_options():
    """Parse command-line options."""
    opt_parser = optparse.OptionParser()
    opt_parser.add_option("--nogui", action="store_true",
                         default=False, help="run the command-line version of SUMO")
    options, args = opt_parser.parse_args()
    return options

def run():
    """Run the simulation step by step."""
    step = 0
    empty_time = 5  # Time in seconds
    lane_empty_timer = {}  # Dictionary to track empty times for each lane

    while traci.simulation.getMinExpectedNumber() > 0:
        traci.simulationStep()
        
        # Check lane occupancy and update timers
        for lane_id in traci.lane.getIDList():
            if traci.lane.getLastStepVehicleNumber(lane_id) == 0:
                if lane_id not in lane_empty_timer:
                    lane_empty_timer[lane_id] = step
                elif step - lane_empty_timer[lane_id] >= empty_time:
                    # Lane is empty for the required time
                    # Example: Switch to the next phase if needed
                    pass
            else:
                if lane_id in lane_empty_timer:
                    del lane_empty_timer[lane_id]

        print(f"Step: {step}")
        step += 1

    traci.close()
    sys.stdout.flush()

if __name__ == "__main__":
    options = get_options()

    # Check for SUMO binary
    try:
        if options.nogui:
            sumoBinary = checkBinary('sumo')
        else:
            sumoBinary = checkBinary('sumo-gui')
    except Exception as e:
        sys.exit(f"Error checking SUMO binary: {e}")

    # Start SUMO with TraCI
    try:
        print("Starting SUMO...")
        traci.start([sumoBinary, "-c", "demo.sumocfg",
                             "--tripinfo-output", "tripinfo.xml"])
        time.sleep(5)
        run()
    except Exception as e:
        sys.exit(f"Error starting SUMO or connecting with TraCI: {e}")