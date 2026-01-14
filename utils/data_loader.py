import yaml
import json
import os
import logging
from typing import Any, Dict, List, Union


class DataLoader:

    @staticmethod
    def load_yaml(file_path: str) -> Union[Dict, List]:
        """
        加载YAML配置文件
        :param file_path: YAML文件路径
        :return: 解析后的数据
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return yaml.safe_load(file)
        except Exception as e:
            logging.error(f"Failed to load YAML file: {file_path}. Error: {str(e)}")
            raise

    @staticmethod
    def load_json(file_path: str) -> Union[Dict, List]:
        """
        加载JSON文件
        :param file_path: JSON文件路径
        :return: 解析后的数据
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except Exception as e:
            logging.error(f"Failed to load JSON file: {file_path}. Error: {str(e)}")
            raise

    @staticmethod
    def load_config(file_name: str, config_dir: str = "configs") -> Any:
        """
        加载配置文件（自动检测YAML或JSON）
        :param file_name: 配置文件名（带或不带扩展名）
        :param config_dir: 配置文件目录，默认为'configs'
        :return: 配置数据
        """
        # 确保目录存在
        os.makedirs(config_dir, exist_ok=True)

        # 处理文件扩展名
        base_name, ext = os.path.splitext(file_name)
        if not ext:
            # 如果没有扩展名，尝试查找支持的格式
            for extension in ['.yaml', '.yml', '.json']:
                test_path = os.path.join(config_dir, file_name + extension)
                if os.path.exists(test_path):
                    file_name = file_name + extension
                    break
            else:
                raise FileNotFoundError(f"No config file found for {file_name} in {config_dir}")
        else:
            test_path = os.path.join(config_dir, file_name)

        # 根据扩展名调用对应的加载函数
        if test_path.endswith(('.yaml', '.yml')):
            return DataLoader.load_yaml(test_path)
        elif test_path.endswith('.json'):
            return DataLoader.load_json(test_path)
        else:
            raise ValueError(f"Unsupported config file format: {test_path}")

    @staticmethod
    def load_test_data(file_name: str, data_dir: str = "test_data") -> Any:
        """
        加载测试数据文件
        :param file_name: 数据文件名（带或不带扩展名）
        :param data_dir: 测试数据目录，默认为'test_data'
        :return: 测试数据
        """
        # 确保目录存在
        os.makedirs(data_dir, exist_ok=True)

        # 处理文件扩展名
        base_name, ext = os.path.splitext(file_name)
        if not ext:
            # 如果没有扩展名，尝试查找支持的格式
            for extension in ['.json', '.yaml', '.yml']:
                test_path = os.path.join(data_dir, file_name + extension)
                if os.path.exists(test_path):
                    file_name = file_name + extension
                    break
            else:
                raise FileNotFoundError(f"No test data file found for {file_name} in {data_dir}")
        else:
            test_path = os.path.join(data_dir, file_name)

        # 根据扩展名调用对应的加载函数
        if test_path.endswith('.json'):
            return DataLoader.load_json(test_path)
        elif test_path.endswith(('.yaml', '.yml')):
            return DataLoader.load_yaml(test_path)
        else:
            raise ValueError(f"Unsupported test data format: {test_path}")

    @staticmethod
    def get_absolute_path(relative_path: str) -> str:
        """
        获取相对于项目根目录的绝对路径
        :param relative_path: 相对路径
        :return: 绝对路径
        """
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(project_root, relative_path)

    @staticmethod
    def save_test_data(data: Any, file_name: str, data_dir: str = "test_data"):
        """
        保存测试数据到文件
        :param data: 要保存的数据
        :param file_name: 文件名
        :param data_dir: 数据目录
        """
        os.makedirs(data_dir, exist_ok=True)
        file_path = os.path.join(data_dir, file_name)

        if file_path.endswith('.json'):
            with open(file_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=4, ensure_ascii=False)
        elif file_path.endswith(('.yaml', '.yml')):
            with open(file_path, 'w', encoding='utf-8') as file:
                yaml.dump(data, file, allow_unicode=True)
        else:
            raise ValueError(f"Unsupported file format for saving: {file_path}")


# 简化函数别名，便于导入使用
load_yaml_config = DataLoader.load_config
load_test_data = DataLoader.load_test_data
save_test_data = DataLoader.save_test_data
get_absolute_path = DataLoader.get_absolute_path