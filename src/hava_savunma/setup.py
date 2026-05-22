from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'hava_savunma'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'worlds'), glob('worlds/*.sdf')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='amet',
    maintainer_email='amet@todo.todo',
    description='Hava Savunma Sistemi',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'radar_node = hava_savunma.radar_node:main',
            'roket_manager_node = hava_savunma.roket_manager_node:main',
            'hedef_manager_node = hava_savunma.hedef_manager_node:main',
            'vizualizasyon_node = hava_savunma.vizualizasyon_node:main',
        ],
    },
)
