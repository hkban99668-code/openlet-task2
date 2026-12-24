#!/usr/bin/env python3
"""R3 monitor v2: /cmd_vel, base pose, cameras, box states/poses, odom, SG100 hand cmd/state -> CSV.
SG100 messages are throttled to ~20 Hz per topic into sg_<tag>.csv (22 joint positions per row)."""
import sys, time, csv
import rospy
from geometry_msgs.msg import Twist, PoseStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import CompressedImage
from std_msgs.msg import UInt8
from kuavo_msgs.msg import SG100HandCommand, SG100HandState

out = sys.argv[1]
dur = float(sys.argv[2]) if len(sys.argv) > 2 else 600.0
sg_out = out.replace('mon_', 'sg_') if 'mon_' in out else out + '.sg'
rows = []
sg_rows = []
t0 = time.time()
last_sg = {'cmd': 0.0, 'state': 0.0}
SG_DT = 0.05

def cb_vel(msg):
    rows.append((time.time(), 'cmd_vel', msg.linear.x, msg.linear.y, 0.0, msg.angular.z, '', '', '', ''))

def cb_pose(msg):
    p = msg.pose.position; q = msg.pose.orientation
    rows.append((time.time(), 'base_link', p.x, p.y, p.z, q.x, q.y, q.z, q.w, ''))

def cb_cam(msg):
    rows.append((time.time(), 'cam_h', msg.header.stamp.to_sec(), len(msg.data), '', '', '', '', '', ''))

def cb_box_state(msg, name):
    rows.append((time.time(), 'state_' + name, int(msg.data), '', '', '', '', '', '', ''))

def cb_box_pose(msg, name):
    p = msg.pose.position
    rows.append((time.time(), name, p.x, p.y, p.z, '', '', '', '', ''))

def cb_odom(msg):
    t = msg.twist.twist
    rows.append((time.time(), 'odom', t.linear.x, t.linear.y, t.angular.z, '', '', '', '', ''))

def _sg_vec(topic, lp, rp):
    now = time.time()
    l = list(lp)[:11]; r = list(rp)[:11]
    l += [float('nan')] * (11 - len(l)); r += [float('nan')] * (11 - len(r))
    sg_rows.append([now, topic] + l + r)

def cb_sg_cmd(msg):
    now = time.time()
    if now - last_sg['cmd'] < SG_DT:
        return
    last_sg['cmd'] = now
    _sg_vec('sg_cmd', msg.left_hand_positions, msg.right_hand_positions)

def cb_sg_state(msg):
    now = time.time()
    if now - last_sg['state'] < SG_DT:
        return
    last_sg['state'] = now
    _sg_vec('sg_state', msg.left_hand_positions, msg.right_hand_positions)

rospy.init_node('r3_monitor', anonymous=True)
from std_msgs.msg import Bool
for i in (1,2):
    rospy.Subscriber("/mujoco/box_%d/bimanual_grasped"%i,Bool,lambda m,i=i: cb_box_state(m,"held%d"%i),queue_size=200)
rospy.Subscriber('/cmd_vel', Twist, cb_vel, queue_size=200)
rospy.Subscriber('/mujoco/base_link/pose', PoseStamped, cb_pose, queue_size=200)
rospy.Subscriber('/cam_h/color/image_raw/compressed', CompressedImage, cb_cam, queue_size=200)
rospy.Subscriber('/cam_l/color/image_raw/compressed', CompressedImage, lambda m: rows.append((time.time(), 'cam_l', m.header.stamp.to_sec(), len(m.data), '', '', '', '', '', '')), queue_size=200)
rospy.Subscriber('/cam_r/color/image_raw/compressed', CompressedImage, lambda m: rows.append((time.time(), 'cam_r', m.header.stamp.to_sec(), len(m.data), '', '', '', '', '', '')), queue_size=200)
rospy.Subscriber('/mujoco/box_1/scoring_state', UInt8, lambda m: cb_box_state(m, 'box_1'), queue_size=200)
rospy.Subscriber('/mujoco/box_2/scoring_state', UInt8, lambda m: cb_box_state(m, 'box_2'), queue_size=200)
rospy.Subscriber('/mujoco/box_1/pose', PoseStamped, lambda m: cb_box_pose(m, 'box1'), queue_size=200)
rospy.Subscriber('/mujoco/box_2/pose', PoseStamped, lambda m: cb_box_pose(m, 'box2'), queue_size=200)
rospy.Subscriber('/odom', Odometry, cb_odom, queue_size=200)
try:
    rospy.Subscriber('/sg100_hand_command', SG100HandCommand, cb_sg_cmd, queue_size=100)
    rospy.Subscriber('/sg100_hand_state', SG100HandState, cb_sg_state, queue_size=100)
    sg_ok = True
except Exception as e:
    print('sg100 subscribe failed:', e)
    sg_ok = False

with open(out, 'w', newline='') as f, open(sg_out, 'w', newline='') as fs:
    w = csv.writer(f)
    ws = csv.writer(fs)
    w.writerow(['t', 'topic', 'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'])
    ws.writerow(['t', 'topic'] + ['L%d' % i for i in range(11)] + ['R%d' % i for i in range(11)])
    f.flush(); fs.flush()
    last = 0.0
    while time.time() - t0 < dur and not rospy.is_shutdown():
        time.sleep(0.05)
        if time.time() - last > 0.5:
            if rows:
                for r in rows:
                    w.writerow(r)
                rows.clear()
                f.flush()
            if sg_rows:
                for r in sg_rows:
                    ws.writerow(r)
                sg_rows.clear()
                fs.flush()
            last = time.time()
    for r in rows:
        w.writerow(r)
    for r in sg_rows:
        ws.writerow(r)
    f.flush(); fs.flush()
