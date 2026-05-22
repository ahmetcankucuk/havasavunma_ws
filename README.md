


# Hava Savunma Sistemi (Air Defense System) - ROS Workspace

Bu depo, otonom hava savunma veya hedef takip sistemlerinin ROS (Robot Operating System) altyapısı kullanılarak modellenmesi, kontrol edilmesi ve görselleştirilmesi için geliştirilmiş bir çalışma alanını (workspace) içermektedir.

Sistem, Python tabanlı kontrol algoritmaları ve RViz üzerinden 3D görselleştirme desteği sunmaktadır. Görüntü işleme ve nesne tespiti (OpenCV, YOLO vb.) entegrasyonlarına uygun bir mimaride tasarlanmıştır.

## 📂 Proje Yapısı

Proje standart bir ROS/ROS 2 çalışma alanı olarak yapılandırılmıştır:

* **`src/hava_savunma/`**: Sistemin ana düğümlerini (nodes), mesajlarını ve mantığını barındıran kaynak ROS paketidir.
* **`havasavunma.py`**: Hava savunma sisteminin hedef tespiti, takip algoritmaları veya ana görev döngüsünü yöneten temel Python betiğidir.
* **`baslat.sh`**: Sistemi tek tıkla ayağa kaldırmak için hazırlanmış başlatma betiğidir. Ortam değişkenlerini ayarlar ve gerekli düğümleri (nodes) sırasıyla çalıştırır.
* **`rviz_config.rviz`**: Geliştirilen sistemin sensör verilerini, hedef konumlarını ve çalışma alanını 3D ortamda anlık olarak izlemek için kullanılan RViz konfigürasyon dosyasıdır.
* **`build/` & `install/` & `log/**`: Derleme dosyalarının, çalıştırılabilir dosyaların ve log kayıtlarının tutulduğu standart ROS dizinleridir.

## 🛠️ Kurulum Gereksinimleri

Projeyi kendi bilgisayarınızda çalıştırmak için aşağıdaki yazılımların kurulu olduğundan emin olun:

* Ubuntu (Önerilen: 20.04 veya 22.04)
* ROS / ROS 2 (Kullanılan sürüme göre)
* Python 3.x ve ilgili kütüphaneler

## 🚀 Kurulum

1. Depoyu çalışma alanınıza klonlayın:
```bash
git clone https://github.com/ahmetcankucuk/havasavunma_ws.git
cd havasavunma_ws

```


2. ROS paketlerini derleyin:
```bash
colcon build
# veya ROS 1 kullanılıyorsa: catkin_make

```


3. Kurulum dosyalarını kaynağa ekleyin:
```bash
source install/setup.bash
# veya ROS 1 kullanılıyorsa: source devel/setup.bash

```



## 🎯 Kullanım

Sistemi manuel olarak veya otomatik betik yardımıyla başlatabilirsiniz.

**Otomatik Başlatma:**
Sistemi ve RViz arayüzünü tek seferde çalıştırmak için bash betiğini kullanın:

```bash
chmod +x baslat.sh
./baslat.sh

```

**Manuel Başlatma:**
Ana Python düğümünü doğrudan çalıştırmak isterseniz:

```bash
python3 havasavunma.py

```

*(Görselleştirme için yeni bir terminalde `rviz2 -d rviz_config.rviz` komutunu çalıştırabilirsiniz.)*

## 🤝 Katkıda Bulunma

1. Bu depoyu forklayın.
2. Yeni bir özellik dalı oluşturun (`git checkout -b ozellik/YeniOzellik`).
3. Değişikliklerinizi commit edin (`git commit -m 'Yeni özellik eklendi'`).
4. Dalınızı uzak sunucuya itin (`git push origin ozellik/YeniOzellik`).
5. Bir Pull Request oluşturun.
