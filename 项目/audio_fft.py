import sys
import numpy as np
import pyaudio
from PyQt5 import QtWidgets, QtCore
import pyqtgraph as pg

# --- 电信级参数 ---
CHUNK = 1024
RATE = 44100
X_AXIS = np.linspace(0, RATE/2, CHUNK//2)

app = QtWidgets.QApplication(sys.argv)
win = pg.GraphicsLayoutWidget(show=True, title="Linux Edge AI 频谱分析仪")
win.resize(800, 400)
plot = win.addPlot(title="实时频谱 (FFT)")
plot.setYRange(0, 100)
plot.setLabel('bottom', '频率', units='Hz')
curve = plot.plot(pen=pg.mkPen('g',width=3))

p = pyaudio.PyAudio()
stream = p.open(format=pyaudio.paInt16, channels=1, rate=RATE,
                input=True, frames_per_buffer=CHUNK)

def update():
    try:
        raw_data = stream.read(CHUNK, exception_on_overflow=False)
        audio_data = np.frombuffer(raw_data, dtype=np.int16)
        
        # 核心：快速傅里叶变换
        fft_mag = np.abs(np.fft.fft(audio_data))[:CHUNK//2]
        mag_db = 20 * np.log10(fft_mag + 1)
        
        # --- 👇 我们新加的“频率追踪引擎” 👇 ---
        # 1. 过滤掉 0Hz 的“直流分量”（环境底噪），从第 5 个数据点开始找最大值
        max_index = np.argmax(fft_mag[5:]) + 5 
        
        # 2. 查字典：根据最大值的索引，找到对应的真实频率 (Hz)
        peak_freq = X_AXIS[max_index]
        
        # 3. 极客打印法：用 \r 让终端在同一行刷新，而不是满屏乱滚
        print(f"🎤 实时最高音调: {peak_freq:6.1f} Hz", end='\r')
        # --- 👆 新加代码结束 👆 ---

        curve.setData(X_AXIS, mag_db)
    except Exception as e:
        print(f"\nError: {e}")
timer = QtCore.QTimer()
timer.timeout.connect(update)
timer.start(20)

if __name__ == '__main__':
    print("分析仪已启动！对着麦克风说话试试。")
    sys.exit(app.exec_())