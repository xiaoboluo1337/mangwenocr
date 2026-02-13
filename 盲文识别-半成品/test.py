"""
中文盲文OCR系统 - 测试脚本
用于测试系统的各项功能
"""

import requests
import json
import base64
from pathlib import Path
import time

# 配置
API_URL = 'http://localhost:5000/api'
TEST_IMAGE_PATH = './test_images/'

class BrailleOCRTester:
    """测试类"""

    def __init__(self, api_url):
        self.api_url = api_url
        self.results = []

    def test_health_check(self):
        """测试健康检查"""
        print("\n[测试1] 健康检查...")
        try:
            response = requests.get(f'{self.api_url}/health', timeout=5)
            if response.status_code == 200:
                print("✓ 健康检查通过")
                print(f"  响应: {response.json()}")
                return True
            else:
                print(f"✗ 健康检查失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ 连接失败: {e}")
            return False

    def test_recognize_with_mock_image(self):
        """测试识别功能（使用模拟图像）"""
        print("\n[测试2] 识别功能（模拟图像）...")
        try:
            # 创建一个简单的模拟图像
            import numpy as np
            import cv2

            # 创建一个简单的图像
            image = np.ones((100, 100, 3), dtype=np.uint8) * 255
            _, buffer = cv2.imencode('.png', image)
            image_base64 = base64.b64encode(buffer).decode()

            payload = {
                'image': f'data:image/png;base64,{image_base64}',
                'scenario': 'ancient',
                'contrast': 1.0,
                'brightness': 0,
                'sharpen': 1.0,
                'confidence': 0.7,
                'lighting': 'normal',
                'settings': {
                    'enableCorrection': True,
                    'enableMultiFrame': True,
                    'enableAutoRotate': True,
                    'enableDenoising': True,
                    'enableSuperResolution': False
                }
            }

            response = requests.post(
                f'{self.api_url}/recognize',
                json=payload,
                timeout=10
            )

            if response.status_code == 200:
                result = response.json()
                print("✓ 识别功能通过")
                print(f"  识别结果: {result.get('chinese', 'N/A')}")
                print(f"  准确度: {result.get('accuracy', 0):.2%}")
                print(f"  处理时间: {result.get('processingTime', 0)}ms")
                return True
            else:
                print(f"✗ 识别失败: {response.status_code}")
                print(f"  错误: {response.text}")
                return False
        except Exception as e:
            print(f"✗ 测试失败: {e}")
            return False

    def test_batch_recognize(self):
        """测试批量识别"""
        print("\n[测试3] 批量识别功能...")
        try:
            import numpy as np
            import cv2

            # 创建多个模拟图像
            images = []
            for i in range(3):
                image = np.ones((100, 100, 3), dtype=np.uint8) * (200 + i * 10)
                _, buffer = cv2.imencode('.png', image)
                image_base64 = base64.b64encode(buffer).decode()
                images.append(f'data:image/png;base64,{image_base64}')

            payload = {'images': images}

            response = requests.post(
                f'{self.api_url}/batch-recognize',
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                print("✓ 批量识别功能通过")
                print(f"  总数: {result.get('total', 0)}")
                print(f"  已处理: {result.get('processed', 0)}")
                return True
            else:
                print(f"✗ 批量识别失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ 测试失败: {e}")
            return False

    def test_preview(self):
        """测试预览功能"""
        print("\n[测试4] 预览功能...")
        try:
            import numpy as np
            import cv2

            image = np.ones((100, 100, 3), dtype=np.uint8) * 200
            _, buffer = cv2.imencode('.png', image)
            image_base64 = base64.b64encode(buffer).decode()

            payload = {
                'image': f'data:image/png;base64,{image_base64}',
                'contrast': 1.2,
                'brightness': 10,
                'sharpen': 1.1,
                'lighting': 'left'
            }

            response = requests.post(
                f'{self.api_url}/preview',
                json=payload,
                timeout=10
            )

            if response.status_code == 200:
                result = response.json()
                print("✓ 预览功能通过")
                print(f"  预览数据长度: {len(result.get('preview', ''))}")
                return True
            else:
                print(f"✗ 预览失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ 测试失败: {e}")
            return False

    def test_performance(self):
        """测试性能"""
        print("\n[测试5] 性能测试...")
        try:
            import numpy as np
            import cv2

            image = np.ones((500, 500, 3), dtype=np.uint8) * 200
            _, buffer = cv2.imencode('.png', image)
            image_base64 = base64.b64encode(buffer).decode()

            payload = {
                'image': f'data:image/png;base64,{image_base64}',
                'scenario': 'homework',
                'contrast': 1.0,
                'brightness': 0,
                'sharpen': 1.0,
                'confidence': 0.7,
                'lighting': 'normal',
                'settings': {
                    'enableCorrection': False,
                    'enableMultiFrame': False,
                    'enableAutoRotate': True,
                    'enableDenoising': False,
                    'enableSuperResolution': False
                }
            }

            start_time = time.time()
            response = requests.post(
                f'{self.api_url}/recognize',
                json=payload,
                timeout=10
            )
            elapsed_time = time.time() - start_time

            if response.status_code == 200:
                print("✓ 性能测试通过")
                print(f"  响应时间: {elapsed_time:.2f}秒")
                if elapsed_time < 3:
                    print("  ✓ 性能优秀")
                elif elapsed_time < 5:
                    print("  ✓ 性能良好")
                else:
                    print("  ⚠ 性能需要优化")
                return True
            else:
                print(f"✗ 性能测试失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ 测试失败: {e}")
            return False

    def run_all_tests(self):
        """运行所有测试"""
        print("=" * 50)
        print("中文盲文OCR系统 - 测试套件")
        print("=" * 50)

        tests = [
            self.test_health_check,
            self.test_recognize_with_mock_image,
            self.test_batch_recognize,
            self.test_preview,
            self.test_performance
        ]

        results = []
        for test in tests:
            try:
                result = test()
                results.append(result)
            except Exception as e:
                print(f"✗ 测试异常: {e}")
                results.append(False)

        # 总结
        print("\n" + "=" * 50)
        print("测试总结")
        print("=" * 50)
        passed = sum(results)
        total = len(results)
        print(f"通过: {passed}/{total}")
        print(f"成功率: {passed/total*100:.1f}%")

        if passed == total:
            print("\n✓ 所有测试通过！系统运行正常。")
        else:
            print(f"\n⚠ 有{total-passed}个测试失败，请检查系统配置。")

        return passed == total

if __name__ == '__main__':
    tester = BrailleOCRTester(API_URL)
    success = tester.run_all_tests()
    exit(0 if success else 1)
