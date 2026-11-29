import time
from behaviour_mod.behaviour import Behaviour
from robobopy.utils.BlobColor import BlobColor

RIVAL_COLOR = BlobColor.RED

# When a red blob counts as a threat
RIVAL_MIN_SIZE = 40
RIVAL_NEAR = 50
DANGER_MIN = 20
DANGER_MAX = 80

# When the rival is out of the way
CLEAR_MIN = 5
CLEAR_MAX = 95

FAST = 7
SLOW = 0
CLEAR_TIME = 3.5
MAX_DODGE_TIME = 10

# Turning limits and getting back on course
MIN_DEVIATION = 35
MAX_DEVIATION = 45
RETURN_TOLERANCE = 4
MAX_RETURN_TIME = 5

# Avoids false positives
CONFIRM_TIME = 0.3


def angle_diff(a, b):
    return (a - b + 180) % 360 - 180


class AvoidRival(Behaviour):
    def __init__(self, robot, supress_list, params):
        super().__init__(robot, supress_list, params)
        self.turn_right = True
        self.seen_since = None

    def take_control(self):
        if self.supress:
            return False
        blob = self.robot.readColorBlob(RIVAL_COLOR)
        rival_close = (
            blob.size > RIVAL_MIN_SIZE and blob.posy > RIVAL_NEAR and DANGER_MIN < blob.posx < DANGER_MAX
        )
        if not rival_close:
            self.seen_since = None
            return False
        if self.seen_since is None:
            self.seen_since = time.time()
        return time.time() - self.seen_since >= CONFIRM_TIME

    # No argument = turn to the dodging side, True/False = force a side
    def _turn(self, right=None):
        if right is None:
            right = self.turn_right
        if right:
            self.robot.moveWheels(FAST, SLOW)
        else:
            self.robot.moveWheels(SLOW, FAST)

    def action(self):
        print("---> control: Avoid Rival")
        for bh in self.supress_list:
            bh.supress = True

        try:
            blob = self.robot.readColorBlob(RIVAL_COLOR)
            # rival on left
            self.turn_right = blob.posx > 50
            yaw0 = self.robot.readOrientationSensor().yaw
            print(f"Rival on posx={blob.posx}, posy={blob.posy}, size={blob.size}, dodging  "
                  f"{'right' if self.turn_right else 'left'} (yaw0={yaw0})")

            # turn away from the rival
            deviation = 0
            start = time.time()
            while not self.stopped() and not self.supress:
                if time.time() - start > MAX_DODGE_TIME:
                    print("Max dodge time reached, stopping")
                    break

                for bh in self.supress_list:
                    bh.supress = True

                self._turn()
                self.robot.wait(0.1)

                blob = self.robot.readColorBlob(RIVAL_COLOR)
                yaw = self.robot.readOrientationSensor().yaw
                deviation = abs(angle_diff(yaw, yaw0))

                rival_clear = blob.size <= RIVAL_MIN_SIZE
                rival_out_of_path = blob.posx < CLEAR_MIN or blob.posx > CLEAR_MAX

                if deviation >= MAX_DEVIATION or \
                        ((rival_clear or rival_out_of_path) and deviation >= MIN_DEVIATION):
                    break

            print(f"Phase 1 done (deviation={deviation:.1f})")

            # go straight to get past the rival
            print("Phase 2: going straight")
            start = time.time()
            while not self.stopped() and not self.supress and time.time() - start < CLEAR_TIME:
                for bh in self.supress_list:
                    bh.supress = True
                self.robot.moveWheels(FAST, FAST)
                self.robot.wait(0.1)

            # turn the other way to get back on course
            print("Phase 3: getting back on course")
            start = time.time()
            while not self.stopped() and not self.supress:
                if time.time() - start > MAX_RETURN_TIME:
                    print("Max return time reached")
                    break

                for bh in self.supress_list:
                    bh.supress = True

                yaw = self.robot.readOrientationSensor().yaw
                error = abs(angle_diff(yaw, yaw0))
                print(f"Phase 3: yaw={yaw:.1f} error={error:.1f}")
                if error <= RETURN_TOLERANCE:
                    print("Rival dodged, back on course")
                    break

                self._turn(not self.turn_right)
                self.robot.wait(0.1)

        finally:
            self.seen_since = None
            self.robot.stopMotors()
            for bh in self.supress_list:
                bh.supress = False