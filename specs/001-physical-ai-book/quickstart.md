# Quickstart Guide

This guide provides instructions for setting up the local native development environment to run the code examples from the book "AI/Spec-Driven Book on Physical AI & Humanoid Robotics".

**Target OS:** Ubuntu 22.04 LTS (recommended)

## 1. System Requirements

- **Operating System:** Ubuntu 22.04 LTS (Jammy Jellyfish)
- **RAM:** 8GB minimum, 16GB or more recommended
- **CPU:** Quad-core processor or better
- **Disk Space:** 50GB free space minimum

## 2. Install ROS 2 Humble Hawksbill

Follow the official ROS 2 documentation for installing Humble Hawksbill on Ubuntu 22.04:
[https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debians.html](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debians.html)

Key steps include:
- Set up locales
- Set up sources
- Install ROS 2 packages (`ros-humble-desktop` recommended)
- Environment setup (`source /opt/ros/humble/setup.bash`)

## 3. Install Gazebo (Ignition)

ROS 2 Humble typically uses Gazebo Garden (part of Ignition Gazebo). Follow the instructions for installing Gazebo with ROS 2:
[https://docs.ros.org/en/humble/Tutorials/Simulators/Ignition-Gazebo/README.html](https://docs.ros.org/en/humble/Tutorials/Simulators/Ignition-Gazebo/README.html)

## 4. Install Nav2

Install the Nav2 stack for ROS 2 Humble:
`sudo apt install ros-humble-nav2-bringup ros-humble-nav2-msgs`

## 5. Install Other Dependencies

```bash
# Common Python dependencies (might be needed later)
sudo apt update
sudo apt install -y python3-pip python3-venv

# Additional build tools for ROS packages
sudo apt install -y build-essential cmake git
```

## 6. Set up the Project Code

1. **Clone the repository:**
   `git clone <repository_url_here>`
   `cd physical-ai-book`

2. **Create and activate Python virtual environment:**
   `python3 -m venv venv`
   `source venv/bin/activate` (Linux/WSL)
   `.\venv\Scripts\activate` (Windows PowerShell)

3. **Install Python dependencies (if any):**
   `pip install -r requirements.txt`

4. **Build ROS 2 packages (colcon workspace):**
   Ensure you are in the project root directory.
   `source /opt/ros/humble/setup.bash` (or your ROS 2 install)
   `cd code`
   `colcon build --symlink-install`
   `source install/setup.bash`

## 7. Run a Test Example

After building, you can try running a simple ROS 2 example. For instance, if you have a `my_publisher` package in `code/src`:

1. Open a new terminal and source your ROS 2 environment:
   `source /opt/ros/humble/setup.bash`
   `cd physical-ai-book/code`
   `source install/setup.bash`
2. Run the publisher node:
   `ros2 run my_publisher my_node_executable`

## 8. Versioning and Hardware

### Versioning
This guide and the accompanying code examples are tested with **ROS 2 Humble Hawksbill** on **Ubuntu 22.04 LTS**. While it may be possible to use other versions, it is strongly recommended that you use the specified versions to avoid compatibility issues. The `requirements.txt` file in the root of the repository lists the tested versions of the Python packages used in this book.

### Hardware
The recommended hardware for running the simulations in this book is detailed in the `research.md` file. If you are using a virtual machine (VM) or the Windows Subsystem for Linux (WSL2), you may need to configure GPU passthrough for Gazebo to run smoothly. Please refer to the official documentation for your virtualization software for more information on how to do this.
- [Gazebo with WSL2](https://gazebosim.org/docs/garden/ros_integration)
- [VirtualBox GPU Passthrough](https://www.virtualbox.org/manual/ch9.html#pcipassthrough)
- [VMware GPU Passthrough](https://docs.vmware.com/en/VMware-vSphere/7.0/com.vmware.vsphere.vm_admin.doc/GUID-5B3CAB26-5D50-4598-9464-B522676E2F47.html)