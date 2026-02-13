"""
盲文识别模块
基于标准盲文规则实现简单的盲文识别
"""

import cv2
import numpy as np
from typing import List, Tuple, Dict

# ==================== 双拼盲文映射表 ====================
# 中文盲文采用双拼方案：声母+韵母

# 声母映射表（21个声母）
BRAILLE_SHENGMU_MAP = {
    (): '',  # 零声母
    (2,): 'b',
    (2, 3): 'p',
    (2, 3, 4): 'm',
    (2, 3, 4, 5): 'f',
    (4,): 'd',
    (4, 5): 't',
    (4, 5, 6): 'n',
    (4, 6): 'l',
    (1, 2, 4): 'g',
    (1, 2, 4, 5): 'k',
    (1, 2, 5): 'h',
    (2, 3, 4, 6): 'j',
    (2, 3, 5, 6): 'q',
    (2, 4, 5, 6): 'x',
    (1, 3, 5): 'zh',
    (1, 3, 6): 'ch',
    (1, 4, 5): 'sh',
    (1, 4, 6): 'r',
    (1, 3, 4): 'z',
    (2, 3, 4, 5, 6): 'c',
    (2, 3, 5): 's',
}

# 韵母映射表（38个韵母）
BRAILLE_YUNMU_MAP = {
    (1,): 'a',
    (1, 2): 'o',
    (1, 3): 'e',
    (2, 4): 'i',
    (1, 3, 4, 6): 'u',
    (3, 4, 6): 'ü',
    (2, 4, 6): 'ai',
    (2, 5, 6): 'ei',
    (1, 4): 'ao',
    (3, 4, 6): 'ou',
    (1, 5, 6): 'iu',
    (1, 5): 'ie',
    (3, 4, 5, 6): 'üe',
    (1, 2, 4, 5, 6): 'er',
    (3, 5, 6): 'an',
    (2, 3, 5, 6): 'en',
    (2, 4, 5): 'in',
    (1, 3, 4, 5, 6): 'un',
    (3, 4, 5): 'ün',
    (4, 5, 6): 'ang',
    (2, 3, 6): 'eng',
    (3, 4): 'ing',
    (1, 2, 3, 4, 5, 6): 'ong',
}

# 旧版单音节映射表（保留用于兼容）
BRAILLE_PINYIN_MAP = {
    # 空白
    (): '',

    # 单个点
    (1,): 'a',
    (2,): 'b',
    (3,): 'c',
    (4,): 'd',
    (5,): 'e',
    (6,): 'f',

    # 两个点
    (1, 2): 'g',
    (1, 3): 'h',
    (1, 4): 'i',
    (1, 5): 'j',
    (1, 6): 'k',
    (2, 3): 'l',
    (2, 4): 'm',
    (2, 5): 'n',
    (2, 6): 'o',
    (3, 4): 'p',
    (3, 5): 'q',
    (3, 6): 'r',
    (4, 5): 's',
    (4, 6): 't',
    (5, 6): 'u',

    # 三个点
    (1, 2, 3): 'v',
    (1, 2, 4): 'w',
    (1, 2, 5): 'x',
    (1, 2, 6): 'y',
    (1, 3, 4): 'z',
    (1, 3, 5): 'zh',
    (1, 3, 6): 'ch',
    (1, 4, 5): 'sh',
    (1, 4, 6): 'r',
    (1, 5, 6): 'z',
    (2, 3, 4): 'c',
    (2, 3, 5): 's',
    (2, 3, 6): 'y',
    (2, 4, 5): 'w',
    (2, 4, 6): 'ai',
    (2, 5, 6): 'ei',
    (3, 4, 5): 'ao',
    (3, 4, 6): 'ou',
    (3, 5, 6): 'an',
    (4, 5, 6): 'ang',

    # 四个点
    (1, 2, 3, 4): 'ba',
    (1, 2, 3, 5): 'pa',
    (1, 2, 3, 6): 'ma',
    (1, 2, 4, 5): 'fa',
    (1, 2, 4, 6): 'da',
    (1, 2, 5, 6): 'ta',
    (1, 3, 4, 5): 'na',
    (1, 3, 4, 6): 'la',
    (1, 3, 5, 6): 'ga',
    (1, 4, 5, 6): 'ka',
    (2, 3, 4, 5): 'ha',
    (2, 3, 4, 6): 'ji',
    (2, 3, 5, 6): 'qi',
    (2, 4, 5, 6): 'xi',
    (3, 4, 5, 6): 'zhi',

    # 五个点
    (1, 2, 3, 4, 5): 'chi',
    (1, 2, 3, 4, 6): 'shi',
    (1, 2, 3, 5, 6): 'ri',
    (1, 2, 4, 5, 6): 'zi',
    (1, 3, 4, 5, 6): 'ci',
    (2, 3, 4, 5, 6): 'si',

    # 六个点（全部凸起）
    (1, 2, 3, 4, 5, 6): 'yu',
}

# 简化的盲文到汉字映射（常用字）
BRAILLE_CHINESE_MAP = {
    # 这是一个简化版本，实际应该有更多映射
    # 单字母映射（基础音节）
    'a': '啊',
    'b': '不',
    'c': '次',
    'd': '的',
    'e': '额',
    'f': '发',
    'g': '个',
    'h': '和',
    'i': '一',
    'j': '就',
    'k': '可',
    'l': '了',
    'm': '们',
    'n': '你',
    'o': '哦',
    'p': '破',
    'q': '去',
    'r': '日',
    's': '是',
    't': '他',
    'u': '无',
    'v': '五',
    'w': '我',
    'x': '下',
    'y': '也',
    'z': '在',
    # 复合音节
    'ai': '爱',
    'an': '安',
    'ang': '昂',
    'ao': '奥',
    'ba': '八',
    'bai': '白',
    'ban': '班',
    'bang': '邦',
    'bao': '宝',
    'be': '贝',
    'ben': '本',
    'beng': '崩',
    'bi': '比',
    'bian': '便',
    'biao': '表',
    'bie': '别',
    'bin': '宾',
    'bing': '病',
    'bo': '波',
    'bu': '布',
    'ca': '擦',
    'cai': '才',
    'can': '餐',
    'cao': '草',
    'ce': '策',
    'cei': '册',
    'cen': '岑',
    'ceng': '层',
    'cha': '查',
    'chai': '拆',
    'chan': '缠',
    'chang': '长',
    'chao': '朝',
    'che': '车',
    'chen': '晨',
    'cheng': '城',
    'chi': '吃',
    'chong': '冲',
    'chou': '丑',
    'chu': '出',
    'chuai': '揣',
    'chuan': '川',
    'chuang': '窗',
    'chui': '吹',
    'chun': '春',
    'chuo': '戳',
    'ci': '次',
    'cong': '从',
    'cu': '粗',
    'cuan': '窜',
    'cui': '催',
    'cun': '存',
    'cuo': '错',
    'da': '大',
    'dai': '代',
    'dan': '单',
    'dang': '当',
    'dao': '道',
    'de': '的',
    'dei': '得',
    'den': '邓',
    'deng': '灯',
    'di': '地',
    'dian': '点',
    'diao': '调',
    'die': '跌',
    'ding': '定',
    'diu': '丢',
    'dong': '东',
    'dou': '都',
    'du': '度',
    'duan': '段',
    'dui': '对',
    'dun': '顿',
    'duo': '多',
    # e 开头
    'e': '额',
    'ei': '诶',
    'en': '恩',
    'eng': '嗯',
    'er': '儿',
    # f 开头
    'fa': '发',
    'fan': '反',
    'fang': '方',
    'fei': '飞',
    'fen': '分',
    'feng': '风',
    'fo': '佛',
    'fou': '否',
    'fu': '福',
    # g 开头
    'ga': '嘎',
    'gai': '该',
    'gan': '干',
    'gang': '刚',
    'gao': '高',
    'ge': '个',
    'gei': '给',
    'gen': '根',
    'geng': '更',
    'gong': '工',
    'gou': '够',
    'gu': '古',
    'gua': '瓜',
    'guai': '怪',
    'guan': '关',
    'guang': '光',
    'gui': '贵',
    'gun': '滚',
    'guo': '国',
    # h 开头
    'ha': '哈',
    'hai': '海',
    'han': '汉',
    'hang': '行',
    'hao': '好',
    'he': '和',
    'hei': '黑',
    'hen': '很',
    'heng': '横',
    'hong': '红',
    'hou': '后',
    'hu': '湖',
    'hua': '花',
    'huai': '怀',
    'huan': '欢',
    'huang': '黄',
    'hui': '会',
    'hun': '混',
    'huo': '火',
    # j 开头
    'ji': '机',
    'jia': '家',
    'jian': '见',
    'jiang': '江',
    'jiao': '叫',
    'jie': '接',
    'jin': '进',
    'jing': '经',
    'jiong': '窘',
    'jiu': '就',
    'ju': '局',
    'juan': '卷',
    'jue': '觉',
    'jun': '军',
    # k 开头
    'ka': '卡',
    'kai': '开',
    'kan': '看',
    'kang': '康',
    'kao': '考',
    'ke': '可',
    'ken': '肯',
    'keng': '坑',
    'kong': '空',
    'kou': '口',
    'ku': '苦',
    'kua': '夸',
    'kuai': '快',
    'kuan': '宽',
    'kuang': '况',
    'kui': '亏',
    'kun': '困',
    'kuo': '扩',
    # l 开头
    'la': '拉',
    'lai': '来',
    'lan': '兰',
    'lang': '郎',
    'lao': '老',
    'le': '乐',
    'lei': '雷',
    'leng': '冷',
    'li': '里',
    'lia': '俩',
    'lian': '连',
    'liang': '两',
    'liao': '了',
    'lie': '列',
    'lin': '林',
    'ling': '零',
    'liu': '六',
    'long': '龙',
    'lou': '楼',
    'lu': '路',
    'luan': '乱',
    'lun': '论',
    'luo': '落',
    'lv': '绿',
    'lve': '略',
    # m 开头
    'ma': '马',
    'mai': '买',
    'man': '满',
    'mang': '忙',
    'mao': '毛',
    'me': '么',
    'mei': '美',
    'men': '门',
    'meng': '梦',
    'mi': '米',
    'mian': '面',
    'miao': '秒',
    'mie': '灭',
    'min': '民',
    'ming': '明',
    'miu': '谬',
    'mo': '么',
    'mou': '某',
    'mu': '木',
    # n 开头
    'na': '那',
    'nai': '奈',
    'nan': '南',
    'nang': '囊',
    'nao': '脑',
    'ne': '呢',
    'nei': '内',
    'nen': '嫩',
    'neng': '能',
    'ni': '你',
    'nian': '年',
    'niang': '娘',
    'niao': '鸟',
    'nie': '捏',
    'nin': '您',
    'ning': '宁',
    'niu': '牛',
    'nong': '农',
    'nou': '耨',
    'nu': '努',
    'nuan': '暖',
    'nun': '嫩',
    'nuo': '诺',
    'nv': '女',
    'nve': '虐',
    # o 开头
    'o': '哦',
    'ou': '欧',
    # p 开头
    'pa': '怕',
    'pai': '排',
    'pan': '盘',
    'pang': '旁',
    'pao': '跑',
    'pei': '配',
    'pen': '盆',
    'peng': '朋',
    'pi': '皮',
    'pian': '片',
    'piao': '票',
    'pie': '撇',
    'pin': '品',
    'ping': '平',
    'po': '破',
    'pou': '剖',
    'pu': '普',
    # q 开头
    'qi': '七',
    'qia': '恰',
    'qian': '前',
    'qiang': '强',
    'qiao': '桥',
    'qie': '切',
    'qin': '亲',
    'qing': '清',
    'qiong': '穷',
    'qiu': '求',
    'qu': '去',
    'quan': '全',
    'que': '却',
    'qun': '群',
    # r 开头
    'ran': '然',
    'rang': '让',
    'rao': '绕',
    're': '热',
    'ren': '人',
    'reng': '扔',
    'ri': '日',
    'rong': '容',
    'rou': '肉',
    'ru': '如',
    'ruan': '软',
    'rui': '瑞',
    'run': '润',
    'ruo': '若',
    # s 开头
    'sa': '撒',
    'sai': '赛',
    'san': '三',
    'sang': '桑',
    'sao': '扫',
    'se': '色',
    'sen': '森',
    'seng': '僧',
    'sha': '沙',
    'shai': '晒',
    'shan': '山',
    'shang': '上',
    'shao': '少',
    'she': '社',
    'shen': '身',
    'sheng': '生',
    'shi': '是',
    'shou': '手',
    'shu': '书',
    'shua': '刷',
    'shuai': '帅',
    'shuan': '栓',
    'shuang': '双',
    'shui': '水',
    'shun': '顺',
    'shuo': '说',
    'si': '四',
    'song': '送',
    'sou': '搜',
    'su': '苏',
    'suan': '算',
    'sui': '岁',
    'sun': '孙',
    'suo': '所',
    # t 开头
    'ta': '他',
    'tai': '太',
    'tan': '谈',
    'tang': '堂',
    'tao': '套',
    'te': '特',
    'teng': '疼',
    'ti': '提',
    'tian': '天',
    'tiao': '条',
    'tie': '铁',
    'ting': '听',
    'tong': '同',
    'tou': '头',
    'tu': '图',
    'tuan': '团',
    'tui': '推',
    'tun': '吞',
    'tuo': '拖',
    # w 开头
    'wa': '挖',
    'wai': '外',
    'wan': '万',
    'wang': '王',
    'wei': '为',
    'wen': '文',
    'weng': '翁',
    'wo': '我',
    'wu': '五',
    # x 开头
    'xi': '西',
    'xia': '下',
    'xian': '先',
    'xiang': '向',
    'xiao': '小',
    'xie': '些',
    'xin': '新',
    'xing': '行',
    'xiong': '雄',
    'xiu': '修',
    'xu': '需',
    'xuan': '选',
    'xue': '学',
    'xun': '寻',
    # y 开头
    'ya': '呀',
    'yan': '言',
    'yang': '样',
    'yao': '要',
    'ye': '也',
    'yi': '一',
    'yin': '因',
    'ying': '应',
    'yo': '哟',
    'yong': '用',
    'you': '有',
    'yu': '与',
    'yuan': '元',
    'yue': '月',
    'yun': '云',
    # z 开头
    'za': '杂',
    'zai': '在',
    'zan': '咱',
    'zang': '脏',
    'zao': '早',
    'ze': '则',
    'zei': '贼',
    'zen': '怎',
    'zeng': '增',
    'zha': '扎',
    'zhai': '宅',
    'zhan': '站',
    'zhang': '张',
    'zhao': '找',
    'zhe': '这',
    'zhen': '真',
    'zheng': '正',
    'zhi': '之',
    'zhong': '中',
    'zhou': '周',
    'zhu': '主',
    'zhua': '抓',
    'zhuai': '拽',
    'zhuan': '转',
    'zhuang': '装',
    'zhui': '追',
    'zhun': '准',
    'zhuo': '桌',
    'zi': '字',
    'zong': '总',
    'zou': '走',
    'zu': '组',
    'zuan': '钻',
    'zui': '最',
    'zun': '尊',
    'zuo': '做',
    # 单独韵母（零声母）
    'ong': '翁',
    'un': '温',
    'üe': '约',
    'ün': '晕',
}

class BrailleRecognizer:
    """盲文识别器"""

    def __init__(self, mode='shuangpin'):
        """
        初始化盲文识别器

        Args:
            mode: 识别模式，'shuangpin'(双拼) 或 'danyin'(单音节)
        """
        self.mode = mode
        self.pinyin_map = BRAILLE_PINYIN_MAP
        self.chinese_map = BRAILLE_CHINESE_MAP
        self.shengmu_map = BRAILLE_SHENGMU_MAP
        self.yunmu_map = BRAILLE_YUNMU_MAP

    def parse_shuangpin(self, braille_codes: List[Tuple[int, ...]]) -> List[str]:
        """
        解析双拼盲文序列为拼音

        Args:
            braille_codes: 盲文点位序列

        Returns:
            拼音列表
        """
        import logging
        logger = logging.getLogger(__name__)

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
                        i += 2  # 跳过声母和韵母
                        continue

            # 检查是否是韵母（零声母）
            if code in self.yunmu_map:
                yunmu = self.yunmu_map[code]
                pinyin_list.append(yunmu)
                i += 1
                continue

            # 无法识别的点位，尝试模糊匹配
            matched = False
            for shengmu_code, shengmu in self.shengmu_map.items():
                if shengmu_code and self._code_similarity(code, shengmu_code) > 0.7:
                    # 找到相似的声母
                    if i + 1 < len(braille_codes):
                        next_code = braille_codes[i + 1]
                        for yunmu_code, yunmu in self.yunmu_map.items():
                            if self._code_similarity(next_code, yunmu_code) > 0.7:
                                pinyin = shengmu + yunmu if shengmu else yunmu
                                pinyin_list.append(pinyin)
                                i += 2
                                matched = True
                                break
                    if matched:
                        break
                    else:
                        pinyin_list.append(shengmu)
                        i += 1
                        matched = True

            if not matched:
                logger.debug(f"无法识别的点位: {code}")
                i += 1

        return pinyin_list

    def _code_similarity(self, code1: Tuple[int, ...], code2: Tuple[int, ...]) -> float:
        """
        计算两个点位编码的相似度

        Args:
            code1: 第一个点位编码
            code2: 第二个点位编码

        Returns:
            相似度（0-1）
        """
        if not code1 or not code2:
            return 0.0

        set1 = set(code1)
        set2 = set(code2)

        # Jaccard相似度
        intersection = len(set1 & set2)
        union = len(set1 | set2)

        if union == 0:
            return 0.0

        return intersection / union

    def detect_braille_points(self, image: np.ndarray, cell_size: int = 30, debug: bool = False) -> List[List[Tuple[int, ...]]]:
        """
        检测图像中的盲文点位

        Args:
            image: 输入图像
            cell_size: 盲文单元格大小（像素）
            debug: 是否保存调试图像

        Returns:
            盲文点位列表，每个元素是一个盲文单元格的点位
        """
        import logging
        logger = logging.getLogger(__name__)

        # 图像预处理
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        h, w = gray.shape

        # 使用CLAHE增强对比度
        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(6, 6))
        gray = clahe.apply(gray)

        if debug:
            cv2.imwrite('debug_1_clahe.jpg', gray)

        # Otsu阈值二值化
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        if debug:
            cv2.imwrite('debug_2c_otsu.jpg', binary)

        # 形态学操作
        kernel = np.ones((3, 3), np.uint8)
        binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)

        if debug:
            cv2.imwrite('debug_2_binary.jpg', binary)

        if debug:
            cv2.imwrite('debug_4_morphology.jpg', binary)

        # 检测轮廓
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if debug:
            debug_contours = image.copy()
            cv2.drawContours(debug_contours, contours, -1, (0, 255, 0), 2)
            cv2.imwrite('debug_5_contours.jpg', debug_contours)

        # 提取点位 - 使用更严格的阈值
        points = []

        for contour in contours:
            area = cv2.contourArea(contour)
            perimeter = cv2.arcLength(contour, True)

            # 更严格的面积过滤
            if perimeter > 0 and 50 < area < 400:
                circularity = 4 * np.pi * area / (perimeter * perimeter)
                # 更严格的圆形度要求
                if circularity > 0.6:
                    M = cv2.moments(contour)
                    if M["m00"] != 0:
                        cx = int(M["m10"] / M["m00"])
                        cy = int(M["m01"] / M["m00"])
                        points.append((cx, cy))

        logger.info(f"检测到 {len(points)} 个候选点位")
        return self._group_points_into_cells(points, cell_size)

    def _group_points_into_cells(self, points: List[Tuple[int, int]], cell_size: int) -> List[List[Tuple[int, ...]]]:
        """
        将检测到的点分组成盲文单元格

        Args:
            points: 点的坐标列表
            cell_size: 单元格大小

        Returns:
            分组后的点位列表
        """
        import logging
        logger = logging.getLogger(__name__)

        if not points:
            return []

        # 自动检测点位间距
        if len(points) >= 2:
            distances = []
            sorted_points = sorted(points, key=lambda p: (p[1], p[0]))
            for i in range(len(sorted_points) - 1):
                for j in range(i + 1, min(i + 10, len(sorted_points))):
                    dist = np.sqrt((sorted_points[i][0] - sorted_points[j][0])**2 +
                                 (sorted_points[i][1] - sorted_points[j][1])**2)
                    if 5 < dist < 200:  # 合理的点位间距范围
                        distances.append(dist)

            if distances:
                # 使用距离的中位数作为cell_size的参考
                median_dist = np.median(distances)
                # 盲文单元格通常高是宽的1.5倍
                cell_height = int(median_dist * 2.0)
                cell_width = int(median_dist * 1.3)
                cell_size = max(cell_height, cell_width, 20)
                logger.info(f"自动检测到的单元格大小: {cell_size}px (基于点位间距: {median_dist:.1f}px)")

        # 使用基于网格的分组方法
        # 首先计算每个点所在的网格位置
        cells_dict = {}

        # 计算盲文单元格的典型尺寸比例
        # 盲文2x3点阵，高度约为宽度的1.5倍
        for x, y in points:
            # 计算行和列
            cell_row = int(y / (cell_size * 0.8))  # 使用较小的行高
            cell_col = int(x / (cell_size * 0.6))  # 使用较小的列宽

            key = (cell_row, cell_col)
            if key not in cells_dict:
                cells_dict[key] = []
            cells_dict[key].append((x, y))

        # 过滤掉点数太少的单元格（可能是噪点）
        min_points_per_cell = 2  # 至少2个点
        max_points_per_cell = 8  # 最多8个点（2x3点阵最多6个点）

        filtered_cells = {}
        for key, pts in cells_dict.items():
            if min_points_per_cell <= len(pts) <= max_points_per_cell:
                filtered_cells[key] = pts

        # 转换为列表并排序
        cells = []
        for key in sorted(filtered_cells.keys()):
            cell_points = filtered_cells[key]
            braille_code = self._points_to_braille_code(cell_points, cell_size)
            if braille_code:  # 只添加非空的编码
                cells.append(braille_code)

        logger.info(f"分组后得到 {len(cells)} 个盲文单元格")
        return cells

    def _points_to_braille_code(self, points: List[Tuple[int, int]], cell_size: int = 30) -> Tuple[int, ...]:
        """
        将单元格内的点转换为盲文编码

        盲文点位排列：
        1 4
        2 5
        3 6

        Args:
            points: 单元格内的点坐标列表
            cell_size: 单元格大小

        Returns:
            盲文编码（凸起点的编号）
        """
        import logging
        logger = logging.getLogger(__name__)

        if not points:
            return ()

        # 如果只有1个点，无法准确判断位置，返回空
        # 这样可以过滤掉不完整的盲文单元格
        if len(points) == 1:
            return ()

        # 按x和y坐标排序
        x_coords = [p[0] for p in points]
        y_coords = [p[1] for p in points]
        min_x, max_x = min(x_coords), max(x_coords)
        min_y, max_y = min(y_coords), max(y_coords)

        # 计算单元格边界
        width = max_x - min_x
        height = max_y - min_y

        # 计算单元格的中心
        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2

        # 判断左列还是右列
        # 使用更精确的分割线
        if width > height:
            # 横向排列为主，使用中线分割
            split_x = center_x
        else:
            # 纵向排列为主，也使用中线
            split_x = center_x

        # 判断上、中、下三行
        # 使用三分法
        if height > 0:
            row_height = height / 3
            split_y1 = min_y + row_height
            split_y2 = min_y + 2 * row_height
        else:
            split_y1 = split_y2 = center_y

        # 检测每个点
        code = []
        for x, y in points:
            # 判断是左列还是右列
            if x < split_x:
                col = 0  # 左列：1, 2, 3
            else:
                col = 1  # 右列：4, 5, 6

            # 判断是上、中还是下
            if y < split_y1:
                row = 0  # 上：1, 4
            elif y < split_y2:
                row = 1  # 中：2, 5
            else:
                row = 2  # 下：3, 6

            # 计算点的编号
            point_num = row * 2 + col + 1
            code.append(point_num)

        # 去重并排序
        code = tuple(sorted(set(code)))

        logger.debug(f"点位 {points} -> 盲文编码 {code}")
        return code

    def recognize(self, image: np.ndarray) -> Dict:
        """
        识别盲文图像

        Args:
            image: 输入图像

        Returns:
            识别结果字典
        """
        try:
            # 检测盲文点位（启用调试模式）
            braille_codes = self.detect_braille_points(image, debug=True)

            if not braille_codes:
                return {
                    'chinese': '未检测到盲文',
                    'pinyin': '',
                    'accuracy': 0,
                    'charCount': 0,
                    'details': '图像中未检测到可识别的盲文点位',
                    'characters': []
                }

            # 调试：打印检测到的点位
            import logging
            logger = logging.getLogger(__name__)
            logger.info(f"检测到 {len(braille_codes)} 个盲文单元格")
            logger.info(f"前10个点位: {braille_codes[:10]}")

            # 统计点位分布
            from collections import Counter
            code_counter = Counter(braille_codes)
            logger.info(f"点位分布: {dict(code_counter.most_common(5))}")

            # 转换为拼音 - 根据模式选择不同的解析方式
            if self.mode == 'shuangpin':
                logger.info(f"使用双拼模式识别")
                pinyin_list = self.parse_shuangpin(braille_codes)
                logger.info(f"解析出 {len(pinyin_list)} 个拼音: {pinyin_list[:10]}")
            else:
                logger.info(f"使用单音节模式识别")
                pinyin_list = []
                unmatched_codes = []
                for code in braille_codes:
                    if code in self.pinyin_map:
                        pinyin_list.append(self.pinyin_map[code])
                    else:
                        # 调试：收集未匹配的点位
                        unmatched_codes.append(code)

                if unmatched_codes:
                    logger.warning(f"有 {len(unmatched_codes)} 个未匹配的点位，前5个: {unmatched_codes[:5]}")

            # 转换为汉字 - 改进映射逻辑
            chinese_list = []
            unmatched_pinyin = []
            for pinyin in pinyin_list:
                if pinyin in self.chinese_map:
                    chinese_list.append(self.chinese_map[pinyin])
                else:
                    # 尝试找到最相似的拼音
                    best_match = self._find_best_pinyin_match(pinyin)
                    if best_match:
                        chinese_list.append(self.chinese_map[best_match])
                        logger.debug(f"拼音 '{pinyin}' 匹配到 '{best_match}'")
                    else:
                        unmatched_pinyin.append(pinyin)

            if unmatched_pinyin:
                logger.warning(f"有 {len(unmatched_pinyin)} 个拼音无法转换为汉字")
                logger.warning(f"未匹配的拼音（前10个）: {unmatched_pinyin[:10]}")

            result_text = ''.join(chinese_list)
            pinyin_text = ' '.join(pinyin_list)  # 用空格分隔拼音，便于阅读

            logger.info(f"成功转换 {len(chinese_list)} 个汉字")
            logger.info(f"识别结果: {result_text}")

            # 如果没有识别出汉字，尝试使用原始点位进行简单匹配
            if not result_text:
                logger.info("尝试使用简单匹配模式...")
                simple_result = self._simple_recognize(braille_codes)
                if simple_result:
                    return simple_result

            return {
                'chinese': result_text if result_text else '识别失败',
                'pinyin': pinyin_text,
                'accuracy': 0.8 if chinese_list else 0.3,
                'charCount': len(chinese_list),
                'details': f'识别{len(braille_codes)}个盲文单元格，转换{len(chinese_list)}个汉字',
                'characters': [{'char': c, 'confidence': 0.8} for c in chinese_list]
            }

        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"识别出错: {e}", exc_info=True)
            return {
                'chinese': '识别出错',
                'pinyin': '',
                'accuracy': 0,
                'charCount': 0,
                'details': f'识别过程中出错: {str(e)}',
                'characters': []
            }

    def _find_best_pinyin_match(self, pinyin: str) -> str:
        """
        找到最相似的拼音匹配

        Args:
            pinyin: 输入的拼音

        Returns:
            匹配的拼音，如果找不到返回空
        """
        # 精确匹配
        if pinyin in self.chinese_map:
            return pinyin

        # 相似拼音映射
        similar_pinyin = {
            'qen': 'qin',  # 可能把 qin 识别成了 qen
            'giu': 'jiu',  # 可能把 jiu 识别成了 giu
            'rer': 'ren',  # 可能把 ren 识别成了 rer
            'u': 'wu',     # 可能缺少声母
            'f': 'fo',     # 可能缺少韵母
            'h': 'he',     # 可能缺少韵母
            'g': 'ge',     # 可能缺少韵母
            'n': 'nen',    # 可能缺少韵母
            'er': 'e',     # er 是特殊韵母
        }

        if pinyin in similar_pinyin:
            matched = similar_pinyin[pinyin]
            if matched in self.chinese_map:
                return matched

        # 尝试前缀匹配
        for known_pinyin in self.chinese_map.keys():
            if pinyin.startswith(known_pinyin) or known_pinyin.startswith(pinyin):
                return known_pinyin

        return ''

    def _simple_recognize(self, braille_codes: List[Tuple[int, ...]]) -> Dict:
        """
        简单识别模式 - 直接使用点位映射

        Args:
            braille_codes: 盲文点位列表

        Returns:
            识别结果字典
        """
        import logging
        logger = logging.getLogger(__name__)

        # 使用旧版单音节映射表进行直接匹配
        matched_chars = []
        confidences = []

        for code in braille_codes:
            if code in self.pinyin_map:
                pinyin = self.pinyin_map[code]
                if pinyin in self.chinese_map:
                    matched_chars.append(self.chinese_map[pinyin])
                    confidences.append(0.8)
                elif pinyin:
                    # 使用默认字符
                    matched_chars.append(pinyin.upper())
                    confidences.append(0.5)
            else:
                # 无法匹配的编码，使用占位符
                matched_chars.append('?')
                confidences.append(0.3)

        if matched_chars:
            result_text = ''.join(matched_chars)
            avg_confidence = sum(confidences) / len(confidences)

            return {
                'chinese': result_text,
                'pinyin': ' '.join([self.pinyin_map.get(c, '?') for c in braille_codes if c in self.pinyin_map]),
                'accuracy': float(avg_confidence),
                'charCount': len(matched_chars),
                'details': f'简单模式识别{len(matched_chars)}个字符',
                'characters': [{'char': c, 'confidence': conf} for c, conf in zip(matched_chars, confidences)]
            }

        return None
