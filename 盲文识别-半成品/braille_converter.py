"""
盲文文本转换模块
实现汉字与盲文文本的互相转换
"""

from typing import List, Tuple, Dict
import logging

logger = logging.getLogger(__name__)

# 导入映射表
from braille_recognizer import (
    BRAILLE_SHENGMU_MAP,
    BRAILLE_YUNMU_MAP,
    BRAILLE_CHINESE_MAP
)

class BrailleConverter:
    """盲文文本转换器"""

    def __init__(self):
        """初始化转换器"""
        self.shengmu_map = BRAILLE_SHENGMU_MAP
        self.yunmu_map = BRAILLE_YUNMU_MAP
        self.chinese_map = BRAILLE_CHINESE_MAP

        # 创建反向映射表
        self.pinyin_to_shengmu = {v: k for k, v in self.shengmu_map.items() if v}
        self.pinyin_to_yunmu = {v: k for k, v in self.yunmu_map.items() if v}
        self.chinese_to_pinyin = {v: k for k, v in self.chinese_map.items()}

    def braille_code_to_unicode(self, code: Tuple[int, ...]) -> str:
        """
        将盲文点位转换为Unicode盲文字符

        Args:
            code: 盲文点位，如 (1, 2, 3)

        Returns:
            Unicode盲文字符，如 '⠇'
        """
        if not code:
            return '⠀'  # 空白盲文

        # Unicode盲文基础码点是 0x2800
        # 点位1-8对应位0-7
        value = 0x2800
        for dot in code:
            if 1 <= dot <= 8:
                value |= (1 << (dot - 1))

        return chr(value)

    def unicode_to_braille_code(self, char: str) -> Tuple[int, ...]:
        """
        将Unicode盲文字符转换为点位

        Args:
            char: Unicode盲文字符，如 '⠇'

        Returns:
            盲文点位，如 (1, 2, 3)
        """
        if not char or ord(char) < 0x2800 or ord(char) > 0x28FF:
            return ()

        value = ord(char) - 0x2800
        dots = []
        for i in range(8):
            if value & (1 << i):
                dots.append(i + 1)

        return tuple(dots)

    def text_to_braille(self, text: str) -> Dict:
        """
        将汉字文本转换为盲文

        Args:
            text: 汉字文本

        Returns:
            转换结果字典
        """
        try:
            # 尝试导入pypinyin
            try:
                from pypinyin import pinyin, Style
                has_pypinyin = True
            except ImportError:
                has_pypinyin = False
                logger.warning("pypinyin未安装，将使用简化的拼音映射")

            result_codes = []
            result_unicode = []
            result_pinyin = []
            failed_chars = []

            for char in text:
                # 跳过空格和标点
                if char in ' \n\t，。！？；：""''（）【】《》':
                    continue

                # 获取拼音
                if has_pypinyin:
                    py = pinyin(char, style=Style.NORMAL, heteronym=False)[0][0]
                else:
                    # 使用反向映射表
                    py = self.chinese_to_pinyin.get(char, None)

                if not py:
                    failed_chars.append(char)
                    continue

                result_pinyin.append(py)

                # 将拼音转换为盲文点位（双拼方式）
                codes = self._pinyin_to_braille_codes(py)
                result_codes.extend(codes)

                # 转换为Unicode盲文
                for code in codes:
                    result_unicode.append(self.braille_code_to_unicode(code))

            return {
                'success': True,
                'braille_codes': result_codes,
                'braille_unicode': ''.join(result_unicode),
                'pinyin': ' '.join(result_pinyin),
                'char_count': len(text),
                'converted_count': len(result_pinyin),
                'failed_chars': failed_chars
            }

        except Exception as e:
            logger.error(f"文本转盲文失败: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e)
            }

    def _pinyin_to_braille_codes(self, py: str) -> List[Tuple[int, ...]]:
        """
        将拼音转换为盲文点位（双拼方式）

        Args:
            py: 拼音，如 'zhong'

        Returns:
            盲文点位列表
        """
        codes = []

        # 尝试匹配声母
        shengmu = ''
        yunmu = py

        # 按长度从长到短匹配声母
        for length in [5, 4, 3, 2, 1]:
            if len(py) >= length:
                test_sm = py[:length]
                if test_sm in self.pinyin_to_shengmu:
                    shengmu = test_sm
                    yunmu = py[length:]
                    break

        # 添加声母点位
        if shengmu and shengmu in self.pinyin_to_shengmu:
            codes.append(self.pinyin_to_shengmu[shengmu])

        # 添加韵母点位
        if yunmu and yunmu in self.pinyin_to_yunmu:
            codes.append(self.pinyin_to_yunmu[yunmu])
        elif py in self.pinyin_to_yunmu:
            # 零声母，直接是韵母
            codes.append(self.pinyin_to_yunmu[py])

        return codes

    def braille_to_text(self, braille_unicode: str) -> Dict:
        """
        将盲文Unicode文本转换为汉字

        Args:
            braille_unicode: Unicode盲文文本

        Returns:
            转换结果字典
        """
        try:
            # 将Unicode盲文转换为点位
            codes = []
            for char in braille_unicode:
                if 0x2800 <= ord(char) <= 0x28FF:
                    code = self.unicode_to_braille_code(char)
                    codes.append(code)

            # 使用双拼解析
            pinyin_list = self._parse_shuangpin(codes)

            # 转换为汉字
            chinese_list = []
            unmatched_pinyin = []

            for py in pinyin_list:
                if py in self.chinese_map:
                    chinese_list.append(self.chinese_map[py])
                else:
                    unmatched_pinyin.append(py)

            result_text = ''.join(chinese_list)

            return {
                'success': True,
                'chinese': result_text,
                'pinyin': ' '.join(pinyin_list),
                'braille_count': len(codes),
                'char_count': len(chinese_list),
                'unmatched_pinyin': unmatched_pinyin
            }

        except Exception as e:
            logger.error(f"盲文转文本失败: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e)
            }

    def _parse_shuangpin(self, braille_codes: List[Tuple[int, ...]]) -> List[str]:
        """
        解析双拼盲文序列为拼音

        Args:
            braille_codes: 盲文点位序列

        Returns:
            拼音列表
        """
        pinyin_list = []
        i = 0

        while i < len(braille_codes):
            code = braille_codes[i]

            # 先检查是否是声母
            if code in self.shengmu_map:
                shengmu = self.shengmu_map[code]

                # 查看下一个是否是韵母
                if i + 1 < len(braille_codes):
                    next_code = braille_codes[i + 1]
                    if next_code in self.yunmu_map:
                        yunmu = self.yunmu_map[next_code]
                        pinyin = shengmu + yunmu if shengmu else yunmu
                        pinyin_list.append(pinyin)
                        i += 2
                        continue

            # 检查是否是韵母（零声母）
            if code in self.yunmu_map:
                yunmu = self.yunmu_map[code]
                pinyin_list.append(yunmu)
                i += 1
                continue

            # 无法识别的点位
            i += 1

        return pinyin_list
