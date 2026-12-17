from setuptools import find_packages
from setuptools import setup

package_name = 'x650_teleop'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=[]),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/rviz', ['rviz/teleop.rviz', 'rviz/dualsense_guide.png']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='CheolMin-Yoon',
    maintainer_email='194582890+CheolMin-Yoon@users.noreply.github.com',
    description='DualSense velocity input and live X650 telemetry for RViz2.',
    license='MIT',
    entry_points={
        'console_scripts': [
            'teleop_joy = x650_teleop.script.teleop_joy:main',
            'flight_view = x650_teleop.script.flight_view:main',
            'dualsense_guide = x650_teleop.script.dualsense_guide:main',
        ],
    },
)
