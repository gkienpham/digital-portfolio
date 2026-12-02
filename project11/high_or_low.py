# Project 11: High or Low (supervised classification)
# Setup: Medium Motor on port E (pointer), Distance Sensor on port F.
#
# Training: turn the pointer by hand to SHORT or TALL, hold the sensor
# over the object, then press LEFT to save the distance and pointer
# position. Press RIGHT when you are done training.
#
# Prediction: hold the sensor over a new object and press LEFT. The
# pointer goes to the position saved with the nearest example(s).
from hub import port, button
import runloop
import motor
import distance_sensor

K = 1             # 1 = Nearest Neighbor. Try 3 for the KNN extension (use an odd number).
MOTOR_SPEED = 200 # degrees per second


async def wait_for_press():
    # Wait until LEFT or RIGHT is pressed and released, then say which one.
    while True:
        if button.pressed(button.LEFT):
            which = button.LEFT
            break
        if button.pressed(button.RIGHT):
            which = button.RIGHT
            break
        await runloop.sleep_ms(10)
    while button.pressed(which):
        await runloop.sleep_ms(10)
    return which


def predict(examples, new_distance):
    # Sort the saved examples by how close their distance is to the new one,
    # then keep the K closest.
    nearest = sorted(examples, key=lambda ex: abs(ex[0] - new_distance))[:K]
    # Go to the middle of their pointer positions. With two answers (SHORT
    # and TALL), the middle one is always on the side most of the K
    # examples agree on, so this is a majority vote. With K = 1 it is
    # just the nearest example's position.
    positions = sorted(ex[1] for ex in nearest)
    return positions[len(positions) // 2]


async def main():
    examples = []  # each example is [distance in mm, pointer position in degrees]

    # Training mode
    print("TRAINING: turn the pointer to SHORT or TALL, then press LEFT.")
    print("Press RIGHT when you are done.")
    while True:
        which = await wait_for_press()
        if which == button.RIGHT:
            if len(examples) >= K:
                break
            print("Save at least", K, "example(s) first.")
            continue

        distance = distance_sensor.distance(port.F)
        position = motor.relative_position(port.E)
        if distance == -1:
            print("No object detected. Try again.")
        else:
            examples.append([distance, position])
            print("Saved example", len(examples), ":", distance, "mm ->", position, "deg")

    # Prediction mode
    print("PREDICTING with K =", K)
    print("Hold the sensor over a new object and press LEFT.")
    while True:
        await wait_for_press()  # either button predicts
        distance = distance_sensor.distance(port.F)
        if distance == -1:
            print("No object detected. Try again.")
            continue
        target = predict(examples, distance)
        print(distance, "mm -> pointer to", target, "deg")
        await motor.run_to_relative_position(port.E, target, MOTOR_SPEED)


runloop.run(main())
