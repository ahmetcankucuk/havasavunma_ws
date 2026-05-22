#!/bin/bash

source /opt/ros/jazzy/setup.bash
source ~/hava_savunma_ws/install/setup.bash

xterm -title "Vizualizasyon" -e "source /opt/ros/jazzy/setup.bash && source ~/hava_savunma_ws/install/setup.bash && ros2 run hava_savunma vizualizasyon_node; bash" &

xterm -title "Hedef Manager" -e "source /opt/ros/jazzy/setup.bash && source ~/hava_savunma_ws/install/setup.bash && ros2 run hava_savunma hedef_manager_node; bash" &

xterm -title "Radar" -e "source /opt/ros/jazzy/setup.bash && source ~/hava_savunma_ws/install/setup.bash && ros2 run hava_savunma radar_node; bash" &

xterm -title "Roket Manager" -e "source /opt/ros/jazzy/setup.bash && source ~/hava_savunma_ws/install/setup.bash && ros2 run hava_savunma roket_manager_node; bash" &

sleep 2

xterm -title "RViz2" -e "source /opt/ros/jazzy/setup.bash && rviz2 -d ~/hava_savunma_ws/rviz_config.rviz; bash" &

echo "✅ Hava Savunma Sistemi başlatıldı!"
