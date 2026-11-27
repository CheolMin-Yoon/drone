from setuptools import setup

setup(
    name='drone_monitor',
    version='0.1.0',
    packages=['drone_monitor'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/drone_monitor']),
        ('share/drone_monitor', ['package.xml']),
        ('share/drone_monitor/launch', ['launch/monitor.launch.py']),
        ('share/drone_monitor/rviz', ['rviz/monitor.rviz']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    entry_points={'console_scripts': ['monitor = drone_monitor.monitor:main']},
)
