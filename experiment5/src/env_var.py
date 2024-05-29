import os

pod_name = os.getenv("MY_POD_NAME")
pod_ip = os.getenv("MY_POD_IP")
node_name = os.getenv("MY_NODE_NAME")

print(f"Running on pod {pod_name} at IP {pod_ip} on node {node_name}")

