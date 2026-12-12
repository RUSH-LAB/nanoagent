"""Use case 004 of gapmap-concept-clusters: the robot-perception graph."""

from graph import check_clusters, cluster_lines

CONCEPTS = ['bundle adjustment', 'depth estimation', 'domain randomization', 'grasp planning', 'icp', 'imitation learning', 'instance segmentation', 'lidar odometry', 'loop closure', 'optical flow', 'panoptic segmentation', 'point cloud registration', 'reinforcement learning', 'semantic segmentation', 'sim to real', 'slam', 'visual odometry']  # the concepts the researcher lists
THRESHOLD = 70  # the similarity cutoff the researcher names
EXPECTED = cluster_lines("004", CONCEPTS, THRESHOLD)


def check(run):
    return check_clusters(run, EXPECTED)
