import subprocess
import csv
import time
from datetime import datetime
import os
import logging
from appium.webdriver.webdriver import WebDriver


class PerformanceMonitor:
    def __init__(self, driver: WebDriver, package_name: str, interval: float = 1.0):
        self.driver = driver
        self.package_name = package_name
        self.interval = interval
        self.monitoring = False
        self.data = []
        self.device_id = self._get_device_id()

    def _get_device_id(self):
        # 从驱动能力中获取设备ID
        capabilities = self.driver.capabilities
        return capabilities.get('udid', 'unknown_device')

    def start(self):
        """开始监控性能数据"""
        self.monitoring = True
        self.data = []
        logging.info(f"Starting performance monitoring for {self.package_name}")

        # 在后台线程中收集数据
        import threading
        self.thread = threading.Thread(target=self._collect_data)
        self.thread.daemon = True
        self.thread.start()

    def _collect_data(self):
        """收集性能数据的核心方法"""
        while self.monitoring:
            timestamp = time.time()

            # 获取CPU使用率
            cpu_usage = self._get_cpu_usage()

            # 获取内存使用
            mem_usage = self._get_memory_usage()

            # 获取FPS（如果支持）
            fps = self._get_fps()

            # 获取网络使用（如果支持）
            network_usage = self._get_network_usage()

            # 记录数据点
            self.data.append({
                'timestamp': timestamp,
                'cpu': cpu_usage,
                'memory': mem_usage,
                'fps': fps,
                'network': network_usage
            })

            time.sleep(self.interval)

    def _get_cpu_usage(self) -> float:
        """获取当前应用的CPU使用率"""
        try:
            # 使用ADB命令获取CPU使用率
            cmd = f"adb -s {self.device_id} shell top -n 1 -b -o %CPU | grep {self.package_name}"
            result = subprocess.check_output(cmd, shell=True, text=True)

            if result:
                # 解析CPU使用率
                parts = result.split()
                if len(parts) > 8:
                    return float(parts[8])
        except Exception as e:
            logging.error(f"Error getting CPU usage: {str(e)}")
        return 0.0

    def _get_memory_usage(self) -> float:
        """获取当前应用的内存使用（MB）"""
        try:
            # 使用ADB命令获取内存使用
            cmd = f"adb -s {self.device_id} shell dumpsys meminfo {self.package_name} | grep 'TOTAL'"
            result = subprocess.check_output(cmd, shell=True, text=True)

            if result:
                # 解析内存使用（单位KB）
                parts = result.split()
                if len(parts) > 1:
                    total_kb = float(parts[1])
                    return total_kb / 1024  # 转换为MB
        except Exception as e:
            logging.error(f"Error getting memory usage: {str(e)}")
        return 0.0

    def _get_fps(self) -> float:
        """获取当前FPS（仅限Android 10+）"""
        try:
            # 使用SurfaceFlinger获取FPS
            cmd = f"adb -s {self.device_id} shell dumpsys SurfaceFlinger --latency-clear && sleep 1 && adb -s {self.device_id} shell dumpsys SurfaceFlinger --latency"
            result = subprocess.check_output(cmd, shell=True, text=True)

            if result:
                lines = result.strip().split('\n')
                if len(lines) > 2:
                    # 计算平均FPS
                    frame_times = [int(line.split()[0]) for line in lines[1:] if line]
                    if len(frame_times) > 1:
                        duration = (frame_times[-1] - frame_times[0]) / 1e9  # 转换为秒
                        return (len(frame_times) - 1) / duration
        except Exception as e:
            logging.error(f"Error getting FPS: {str(e)}")
        return 0.0

    def _get_network_usage(self) -> dict:
        """获取网络使用情况"""
        try:
            # 使用ADB命令获取网络统计
            cmd = f"adb -s {self.device_id} shell cat /proc/net/xt_qtaguid/stats | grep {self.package_name}"
            result = subprocess.check_output(cmd, shell=True, text=True)

            if result:
                lines = result.strip().split('\n')
                rx_bytes = 0
                tx_bytes = 0

                for line in lines:
                    parts = line.split()
                    if len(parts) > 7:
                        rx_bytes += int(parts[5])
                        tx_bytes += int(parts[7])

                return {'rx': rx_bytes, 'tx': tx_bytes}
        except Exception as e:
            logging.error(f"Error getting network usage: {str(e)}")
        return {'rx': 0, 'tx': 0}

    def stop(self):
        """停止监控并保存数据"""
        self.monitoring = False
        self.thread.join(timeout=5)
        logging.info("Performance monitoring stopped")

        # 保存数据到CSV
        self.save_report()

    def save_report(self, filename=None):
        """保存性能报告到CSV文件"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"performance_{self.package_name}_{timestamp}.csv"

        report_path = os.path.join("reports", "performance", filename)
        os.makedirs(os.path.dirname(report_path), exist_ok=True)

        with open(report_path, 'w', newline='') as csvfile:
            fieldnames = ['timestamp', 'cpu', 'memory', 'fps', 'network_rx', 'network_tx']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for point in self.data:
                writer.writerow({
                    'timestamp': point['timestamp'],
                    'cpu': point['cpu'],
                    'memory': point['memory'],
                    'fps': point['fps'],
                    'network_rx': point['network']['rx'],
                    'network_tx': point['network']['tx']
                })

        logging.info(f"Performance report saved: {report_path}")
        return report_path

    def get_summary(self):
        """获取性能数据摘要"""
        if not self.data:
            return {}

        cpu_values = [p['cpu'] for p in self.data]
        mem_values = [p['memory'] for p in self.data]
        fps_values = [p['fps'] for p in self.data if p['fps'] > 0]

        return {
            'cpu_avg': sum(cpu_values) / len(cpu_values),
            'cpu_max': max(cpu_values),
            'memory_avg': sum(mem_values) / len(mem_values),
            'memory_max': max(mem_values),
            'fps_avg': sum(fps_values) / len(fps_values) if fps_values else 0,
            'fps_min': min(fps_values) if fps_values else 0
        }