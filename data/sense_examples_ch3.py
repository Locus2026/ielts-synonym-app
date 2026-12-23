# -*- coding: utf-8 -*-
"""第3章 真正多义词的义项 + 义项级例句（离线生成）。"""
SENSE_EX = {
    "c3-013": {"senses": ["v. 遗留，剩余", "n. 遗留物，残骸"], "exS": [
        ["Only a few minutes remain before the train leaves.", "距离火车发车只剩几分钟了。"],
        ["The remains of the old castle still stand on the hill.", "古堡的残骸仍矗立在山丘上。"]]},
    "c3-022": {"senses": ["n. 痕迹，踪迹", "v. 追溯，追查"], "exS": [
        ["The police found no trace of the missing man.", "警方没有发现失踪男子的任何踪迹。"],
        ["The custom can be traced back to ancient Rome.", "这一习俗可以追溯到古罗马。"]]},
    "c3-026": {"senses": ["v. 代表", "v. 占（比例）"], "exS": [
        ["Each dot on the map represents one hundred people.", "地图上的每个点代表一百人。"],
        ["Women represent about half of the workforce.", "女性约占劳动力的一半。"]]},
    "c3-027": {"senses": ["v. 理解", "v. 解释", "v. 口译"], "exS": [
        ["How you interpret the results depends on your background.", "如何理解这些结果取决于你的背景。"],
        ["The data can be interpreted in several different ways.", "这些数据可以有多种不同的解释。"],
        ["She interpreted for the foreign visitors at the meeting.", "她在会上为外国来宾做口译。"]]},
    "c3-057": {"senses": ["v. 采用，采纳", "v. 领养"], "exS": [
        ["The company decided to adopt a new approach to marketing.", "公司决定采用新的营销方式。"],
        ["They adopted a little girl from the orphanage.", "他们从孤儿院领养了一个小女孩。"]]},
    "c3-063": {"senses": ["adj. 本土的，当地的", "adj. 天生的"], "exS": [
        ["The native plants here grow well in the dry soil.", "这里的本土植物在干旱土壤中长势良好。"],
        ["He has a native talent for drawing.", "他天生就有绘画的天赋。"]]},
    "c3-068": {"senses": ["n. 存在", "n. 仪态，风度"], "exS": [
        ["The presence of water suggests there may be life.", "水的存在表明那里可能有生命。"],
        ["She has a calm presence that puts people at ease.", "她举止沉稳，让人感到安心。"]]},
    "c3-069": {"senses": ["n. 缺席", "n. 缺乏"], "exS": [
        ["His absence from the meeting was noticed by everyone.", "大家注意到了他缺席了会议。"],
        ["In the absence of evidence, the case was dropped.", "由于缺乏证据，这个案子被撤销了。"]]},
    "c3-073": {"senses": ["v. 分布", "v. 分发"], "exS": [
        ["This kind of tree is widely distributed across Asia.", "这种树广泛分布在亚洲各地。"],
        ["Volunteers distributed food to the homeless.", "志愿者向无家可归者分发食物。"]]},
    "c3-075": {"senses": ["adj. 清楚的，明显的", "adj. 不同的"], "exS": [
        ["There is a distinct smell of smoke in the room.", "房间里有一股明显的烟味。"],
        ["The two species are quite distinct from each other.", "这两个物种彼此截然不同。"]]},
    "c3-077": {"senses": ["n. 保护", "n. 守恒"], "exS": [
        ["Wildlife conservation is important for biodiversity.", "野生动物保护对生物多样性很重要。"],
        ["The conservation of energy is a basic law of physics.", "能量守恒是物理学的基本定律。"]]},
    "c3-108": {"senses": ["n. 胚胎", "n. 萌芽状态"], "exS": [
        ["The embryo develops inside the egg before hatching.", "胚胎在孵化前于蛋内发育。"],
        ["The plan is still in embryo and needs more detail.", "这个计划仍处于萌芽阶段，还需要更多细节。"]]},
    "c3-112": {"senses": ["v. 繁殖", "v. 复制"], "exS": [
        ["These insects reproduce very quickly in warm weather.", "这些昆虫在温暖天气里繁殖得很快。"],
        ["It is illegal to reproduce this book without permission.", "未经许可复制这本书是违法的。"]]},
    "c3-123": {"senses": ["n. 组织（生物）", "n. 纸巾"], "exS": [
        ["The disease attacks the muscle tissue of the body.", "这种疾病侵袭人体的肌肉组织。"],
        ["She wiped her tears with a tissue.", "她用纸巾擦去眼泪。"]]},
    "c3-132": {"senses": ["n. 外衣，外套", "n. 皮毛"], "exS": [
        ["He put on his coat and left the house.", "他穿上外套离开了家。"],
        ["The dog has a thick coat that keeps it warm in winter.", "这只狗的皮毛很厚，冬天能保暖。"]]},
    "c3-139": {"senses": ["v. 照亮", "v. 阐明"], "exS": [
        ["The full moon illuminated the path through the forest.", "满月照亮了穿过森林的小路。"],
        ["The report illuminates the causes of the crisis.", "这份报告阐明了危机的成因。"]]},
    "c3-156": {"senses": ["v. 继承", "v. 经遗传获得"], "exS": [
        ["She inherited a large house from her grandmother.", "她从祖母那里继承了一栋大房子。"],
        ["He inherited his father's musical talent.", "他遗传了父亲的音乐天赋。"]]},
    "c3-161": {"senses": ["n. 核，中心", "n. 原子核，细胞核"], "exS": [
        ["These two families form the nucleus of the community.", "这两个家庭构成了社区的核心。"],
        ["The nucleus of an atom contains protons and neutrons.", "原子核含有质子和中子。"]]},
    "c3-175": {"senses": ["n. 饮食，日常食物", "v. 节食"], "exS": [
        ["A healthy diet should include plenty of vegetables.", "健康的饮食应包含大量蔬菜。"],
        ["She is dieting to lose weight before the wedding.", "她正在节食，想在婚礼前减肥。"]]},
    "c3-181": {"senses": ["adj. 易损的，脆弱的", "adj. 虚弱的"], "exS": [
        ["Be careful with these fragile glass dishes.", "小心这些易碎的玻璃盘。"],
        ["He looked fragile after his long illness.", "久病之后他看起来很虚弱。"]]},
    "c3-182": {"senses": ["adj. 身体的", "adj. 物质的"], "exS": [
        ["Regular exercise improves physical fitness.", "规律锻炼能增强体质。"],
        ["The physical world follows the laws of nature.", "物质世界遵循自然规律。"]]},
    "c3-189": {"senses": ["n. 流行病", "adj. 盛行的"], "exS": [
        ["The flu epidemic spread rapidly across the city.", "流感疫情在全市迅速蔓延。"],
        ["Violence has become epidemic in some areas.", "暴力在某些地区已经泛滥成灾。"]]},
    "c3-190": {"senses": ["v. 传染，感染", "v. 污染"], "exS": [
        ["The virus can infect people of all ages.", "这种病毒能感染所有年龄段的人。"],
        ["The leaking chemicals infected the river water.", "泄漏的化学物质污染了河水。"]]},
    "c3-191": {"senses": ["n. 症状", "n. 征兆"], "exS": [
        ["Fever is a common symptom of the flu.", "发烧是流感的常见症状。"],
        ["The traffic jams are a symptom of the city's growth.", "交通堵塞是这座城市发展的征兆。"]]},
    "c3-192": {"senses": ["v. 遭受，经受", "v. 受苦"], "exS": [
        ["The region suffered heavy losses in the flood.", "该地区在洪水中遭受了重大损失。"],
        ["Many people are still suffering from hunger.", "许多人仍在挨饿受苦。"]]},
    "c3-195": {"senses": ["n. 主人，东道主", "n. 宿主"], "exS": [
        ["The host welcomed the guests at the door.", "主人在门口迎接客人。"],
        ["The mosquito is the host that carries the virus.", "蚊子是携带这种病毒的宿主。"]]},
    "c3-199": {"senses": ["v. 治疗", "v. 纠正，补救"], "exS": [
        ["This herb was used to remedy various diseases.", "这种草药曾被用来治疗各种疾病。"],
        ["The company acted quickly to remedy the mistake.", "公司迅速采取行动纠正了这个错误。"]]},
    "c3-206": {"senses": ["v. 腐烂", "v. 衰败"], "exS": [
        ["The fallen leaves decay quickly in the forest.", "落叶在森林里很快腐烂。"],
        ["The old buildings were left to decay over the years.", "这些老建筑年久失修，日渐衰败。"]]},
    "c3-207": {"senses": ["n. 死亡率", "n. 死亡人数"], "exS": [
        ["Infant mortality has fallen sharply in recent decades.", "近几十年来婴儿死亡率大幅下降。"],
        ["The war caused a high mortality among civilians.", "战争导致平民大量死亡。"]]},
    "c3-208": {"senses": ["n. 死亡（事故）", "n. 致命性"], "exS": [
        ["The accident caused several fatalities on the road.", "这起事故在道路上造成数人死亡。"],
        ["The fatality of the disease makes it a serious threat.", "这种疾病的致命性使其成为严重威胁。"]]},
    "c3-215": {"senses": ["n. 工艺，手艺", "v. 精心制作"], "exS": [
        ["The villagers are famous for their pottery craft.", "村民们以陶器工艺闻名。"],
        ["The carpenter crafted a beautiful wooden table.", "木匠精心制作了一张漂亮的木桌。"]]},
    "c3-224": {"senses": ["v. 服务", "v. 供……使用", "v. 发球"], "exS": [
        ["The restaurant serves fresh local food.", "这家餐厅供应新鲜的本地食物。"],
        ["This room serves as both a study and a bedroom.", "这个房间既当书房又当卧室。"],
        ["She served the ball so fast that no one could return it.", "她发的球太快，没人能接住。"]]},
    "c3-239": {"senses": ["n. 月亮", "n. 卫星"], "exS": [
        ["The moon was bright and full last night.", "昨晚月亮又圆又亮。"],
        ["Jupiter has more than sixty moons.", "木星有六十多颗卫星。"]]},
    "c3-245": {"senses": ["v. 使倾斜", "v. 使倾向于"], "exS": [
        ["She tilted her head to one side and smiled.", "她歪着头笑了。"],
        ["The new evidence tilted the case in his favour.", "新的证据使案子朝他有利的方向倾斜。"]]},
    "c3-256": {"senses": ["n. 大气层", "n. 气氛"], "exS": [
        ["The rocket left the earth's atmosphere within minutes.", "火箭几分钟内就飞离了地球大气层。"],
        ["The cafe has a warm and friendly atmosphere.", "这家咖啡馆气氛温馨友好。"]]},
    "c3-262": {"senses": ["n. 化合物", "n. 复合物"], "exS": [
        ["Water is a compound made of hydrogen and oxygen.", "水是由氢和氧组成的化合物。"],
        ["The wall was built from a compound of sand and cement.", "这堵墙是用沙和水泥的混合物砌成的。"]]},
    "c3-295": {"senses": ["adj. 动态的，不断变化的", "adj. 充满活力的"], "exS": [
        ["The market is dynamic and changes every day.", "市场是动态的，每天都在变化。"],
        ["She is a dynamic young leader full of ideas.", "她是一位充满活力和想法的年轻领导者。"]]},
    "c3-297": {"senses": ["v. 喷发", "v. 爆发"], "exS": [
        ["The volcano erupted after being quiet for years.", "这座火山沉寂多年后喷发了。"],
        ["Violence erupted in the city after the announcement.", "消息公布后，城市里爆发了暴力冲突。"]]},
    "c3-300": {"senses": ["n. 团，块", "n. 大众，大量"], "exS": [
        ["A mass of dark cloud hung over the hills.", "一团乌云笼罩在山丘上空。"],
        ["The mass of people oppose the new law.", "大多数人反对这项新法律。"]]},
    "c3-301": {"senses": ["n. 体积，容积", "n. 总量，数量"], "exS": [
        ["The volume of the box is one cubic metre.", "这个箱子的体积是一立方米。"],
        ["The volume of traffic on the road has doubled.", "这条路上的车流量翻了一番。"]]},
    "c3-303": {"senses": ["n. 内容", "n. 含量"], "exS": [
        ["The content of the article was easy to understand.", "这篇文章的内容很容易理解。"],
        ["The drink has a high sugar content.", "这种饮料的含糖量很高。"]]},
    "c3-309": {"senses": ["n. 特性，性质", "n. 财产，所有物"], "exS": [
        ["Hardness is an important property of steel.", "硬度是钢的一种重要特性。"],
        ["These books are the property of the library.", "这些书是图书馆的财产。"]]},
    "c3-310": {"senses": ["adj. 僵硬的", "adj. 死板的"], "exS": [
        ["The body had become rigid and cold.", "尸体已经变得僵硬冰冷。"],
        ["The school has a rigid set of rules.", "这所学校有一套死板的规章制度。"]]},
    "c3-316": {"senses": ["n. 模式，规律", "n. 图案"], "exS": [
        ["Scientists study the pattern of ocean currents.", "科学家研究洋流的规律。"],
        ["The cloth has a pattern of red and blue squares.", "这块布上有红蓝相间的方格图案。"]]},
    "c3-334": {"senses": ["n. 礁石", "n. 矿脉"], "exS": [
        ["The ship was wrecked on a coral reef.", "这艘船在珊瑚礁上触礁失事。"],
        ["The miners discovered a rich reef of gold.", "矿工们发现了一条富金矿脉。"]]},
    "c3-339": {"senses": ["n. 瑕疵，缺点", "n. 裂痕，裂缝"], "exS": [
        ["The main flaw in the plan is its high cost.", "这个计划的主要缺点是成本太高。"],
        ["The vase has a small flaw in its surface.", "这个花瓶表面有一道小裂痕。"]]},
    "c3-342": {"senses": ["n. 存款，押金", "n. 沉积物"], "exS": [
        ["He made a large deposit into his bank account.", "他向银行账户存入了一大笔钱。"],
        ["The river left a deposit of mud on the fields.", "河水在田地里留下了一层淤泥。"]]},
    "c3-345": {"senses": ["v. 溶解", "v. 解除，解散"], "exS": [
        ["Salt dissolves quickly in warm water.", "盐在温水中溶解得很快。"],
        ["The company was dissolved after the scandal.", "丑闻之后这家公司被解散了。"]]},
    "c3-350": {"senses": ["v. 凝结", "v. 压缩，浓缩"], "exS": [
        ["Steam condenses into water when it cools.", "水蒸气冷却时凝结成水。"],
        ["The article condenses a whole book into two pages.", "这篇文章把整本书浓缩成了两页。"]]},
    "c3-351": {"senses": ["v. 使沉淀", "v. 加速，促成"], "exS": [
        ["The cooling liquid precipitated salt crystals.", "冷却的液体沉淀出了盐晶体。"],
        ["The crisis precipitated a sudden change in policy.", "这场危机加速了政策的突然转变。"]]},
    "c3-353": {"senses": ["n. 光谱", "n. 范围"], "exS": [
        ["White light can be split into a spectrum of colours.", "白光可以分解成光谱。"],
        ["The survey covers a broad spectrum of opinions.", "这项调查涵盖了范围广泛的意见。"]]},
    "c3-357": {"senses": ["v. 反射", "v. 反映，体现"], "exS": [
        ["The mirror reflects light onto the wall.", "镜子把光反射到墙上。"],
        ["Her work reflects her deep love of nature.", "她的作品反映了她对自然的深爱。"]]},
    "c3-375": {"senses": ["n. 咒语", "n. 一段时间", "v. 拼写"], "exS": [
        ["The witch cast a spell on the prince.", "女巫对王子施了咒语。"],
        ["We had a long spell of hot weather last month.", "上个月我们经历了一段长时间的炎热天气。"],
        ["Could you spell your name for me, please?", "请把你的名字拼写一下好吗？"]]},
    "c3-382": {"senses": ["n. 殖民地", "n. 群落"], "exS": [
        ["The country was once a British colony.", "这个国家曾是英国的殖民地。"],
        ["A colony of ants lives under the stone.", "一群蚂蚁生活在石头下面。"]]},
    "c3-419": {"senses": ["n. 酋长，首领", "adj. 主要的，首要的"], "exS": [
        ["The chief of the village welcomed the visitors.", "村长欢迎了来访者。"],
        ["Safety is our chief concern.", "安全是我们最关心的问题。"]]},
    "c3-421": {"senses": ["n. 典礼，仪式", "n. 习惯，惯例"], "exS": [
        ["The wedding ritual was held in the old church.", "婚礼仪式在古老的教堂举行。"],
        ["Drinking tea is a daily ritual for many people.", "喝茶是许多人的日常习惯。"]]},
    "c3-424": {"senses": ["adj. 神圣的", "adj. 宗教的"], "exS": [
        ["The mountain is considered sacred by the local people.", "当地人认为这座山是神圣的。"],
        ["The temple holds sacred texts and relics.", "这座寺庙保存着宗教经文和圣物。"]]},
    "c3-435": {"senses": ["n. 弓", "v. 鞠躬"], "exS": [
        ["The hunter drew his bow and aimed at the deer.", "猎人拉开弓瞄准了鹿。"],
        ["The performers bowed to the audience at the end.", "表演结束时演员们向观众鞠躬。"]]},
    "c3-443": {"senses": ["v. 开垦，耕作", "v. 培养"], "exS": [
        ["The farmers cultivated the land for rice.", "农民们开垦土地种植水稻。"],
        ["Reading helps cultivate a child's imagination.", "阅读有助于培养孩子的想象力。"]]},
    "c3-447": {"senses": ["n. 放牧", "n. 牧草"], "exS": [
        ["The sheep were sent out for grazing in the field.", "羊被放到田野里吃草。"],
        ["The dry grazing could not feed all the cattle.", "干旱的牧草养不活所有的牛。"]]},
    "c3-448": {"senses": ["n. 拥有", "n. 所有物，财产"], "exS": [
        ["The possession of land gave the family great power.", "拥有土地给了这个家族巨大的权力。"],
        ["He packed his few possessions and left the town.", "他收拾起仅有的几件财物离开了小镇。"]]},
    "c3-451": {"senses": ["n. 剥夺", "n. 缺乏，匮乏"], "exS": [
        ["The prisoners suffered severe deprivation of sleep.", "囚犯们遭受了严重的睡眠剥夺。"],
        ["Many children grow up in poverty and deprivation.", "许多孩子在贫困和匮乏中长大。"]]},
    "c3-467": {"senses": ["adj. 生的，未煮熟的", "adj. 未加工的"], "exS": [
        ["Eating raw fish can be risky for your health.", "吃生鱼可能对健康有风险。"],
        ["The factory imports raw cotton from abroad.", "这家工厂从国外进口原棉。"]]},
    "c3-472": {"senses": ["n. 一击，一打", "n. 一笔，笔画"], "exS": [
        ["He killed the snake with one stroke of the stick.", "他用棍子一击打死了那条蛇。"],
        ["She painted the picture with bold strokes of the brush.", "她以粗犷的笔触画了这幅画。"]]},
    "c3-487": {"senses": ["n. 容器", "n. 船，舰"], "exS": [
        ["The laboratory uses glass vessels for experiments.", "实验室用玻璃容器做实验。"],
        ["A large vessel was seen entering the harbour.", "有人看到一艘大船驶入港口。"]]},
    "c3-504": {"senses": ["n. 柱子", "n. 支柱，栋梁"], "exS": [
        ["The temple is supported by tall stone pillars.", "这座寺庙由高大的石柱支撑。"],
        ["She is a pillar of the local community.", "她是当地社区的中坚人物。"]]},
    "c3-509": {"senses": ["v. 盛行，流行", "v. 战胜，占上风"], "exS": [
        ["This custom still prevails in the countryside.", "这种习俗在农村仍然盛行。"],
        ["In the end, common sense prevailed.", "最终，理智占了上风。"]]},
    "c3-555": {"senses": ["n. 看守，卫兵", "v. 保卫，守卫"], "exS": [
        ["A guard stood at the gate of the palace.", "一名卫兵站在宫殿门口。"],
        ["The soldiers were ordered to guard the bridge.", "士兵们奉命守卫这座桥。"]]},
    "c3-581": {"senses": ["v. 投递，递送", "v. 交付，兑现"], "exS": [
        ["The postman delivers letters every morning.", "邮递员每天早上投递信件。"],
        ["The company promised to deliver the goods on time.", "公司承诺按时交付货物。"]]},
    "c3-585": {"senses": ["v. 消费，消耗", "v. 食用，饮用"], "exS": [
        ["Cars consume a large amount of fuel every year.", "汽车每年消耗大量燃料。"],
        ["People should consume more fresh fruit and vegetables.", "人们应该多吃新鲜的水果和蔬菜。"]]},
    "c3-592": {"senses": ["n. 职业", "n. 占领，占据"], "exS": [
        ["Please state your name and occupation on the form.", "请在表格上填写你的姓名和职业。"],
        ["The occupation of the city lasted for three years.", "对该城的占领持续了三年。"]]},
    "c3-594": {"senses": ["v. 润滑", "v. 促进，使顺畅"], "exS": [
        ["Oil is used to lubricate the moving parts of machines.", "油被用来润滑机器的运动部件。"],
        ["A little wine lubricated the conversation.", "一点酒使谈话变得顺畅起来。"]]},
    "c3-596": {"senses": ["n. 首都", "n. 资本，资金"], "exS": [
        ["Beijing is the capital of China.", "北京是中国的首都。"],
        ["The company needs more capital to expand its business.", "公司需要更多资金来扩大业务。"]]},
    "c3-598": {"senses": ["n. 兴趣", "n. 利息", "n. 利益"], "exS": [
        ["She has a strong interest in history.", "她对历史有浓厚的兴趣。"],
        ["The bank pays interest on your savings.", "银行会为你的存款支付利息。"],
        ["The decision was made in the interest of public safety.", "这个决定是为了公共安全的利益而做出的。"]]},
    "c3-607": {"senses": ["n. 风俗，习惯", "n. 海关"], "exS": [
        ["It is the custom here to take off your shoes indoors.", "进屋脱鞋是这里的风俗。"],
        ["We had to declare the goods at customs.", "我们必须在海关申报这些货物。"]]},
    "c3-615": {"senses": ["n. 分期付款", "n. 安装"], "exS": [
        ["He is paying for the car in monthly installments.", "他按月分期付款购买这辆车。"],
        ["The installation of the software takes a few minutes.", "这个软件的安装只需几分钟。"]]},
    "c3-619": {"senses": ["v. 调节，控制", "v. 管理"], "exS": [
        ["The body regulates its own temperature.", "人体能自行调节体温。"],
        ["The government regulates the sale of medicines.", "政府管理药品的销售。"]]},
    "c3-640": {"senses": ["n. 提供，供给", "n. 准备，预备"], "exS": [
        ["The provision of clean water is a basic need.", "提供清洁用水是一项基本需求。"],
        ["They made provision for the winter by storing food.", "他们储存食物为过冬做准备。"]]},
    "c3-648": {"senses": ["n. 萧条，不景气", "n. 沮丧，抑郁"], "exS": [
        ["Many businesses closed during the economic depression.", "经济萧条期间许多企业倒闭了。"],
        ["He sank into deep depression after losing his job.", "失业后他陷入了深深的抑郁。"]]},
    "c3-650": {"senses": ["n. 国家", "n. 州", "v. 陈述，声明"], "exS": [
        ["The state has a duty to protect its citizens.", "国家有责任保护其公民。"],
        ["California is a state in the western United States.", "加利福尼亚是美国西部的一个州。"],
        ["The report clearly states the aims of the project.", "这份报告清楚地陈述了项目的目标。"]]},
    "c3-665": {"senses": ["n. 权威", "n. 权力，职权"], "exS": [
        ["She is a leading authority on ancient art.", "她是古代艺术方面的权威。"],
        ["The police have the authority to search the building.", "警方有权搜查这栋建筑。"]]},
    "c3-666": {"senses": ["adj. 法律的", "adj. 合法的"], "exS": [
        ["He sought legal advice before signing the contract.", "签合同前他咨询了法律意见。"],
        ["It is perfectly legal to sell these products.", "销售这些产品是完全合法的。"]]},
    "c3-669": {"senses": ["n. 特权", "n. 荣幸"], "exS": [
        ["Education should be a right, not a privilege.", "教育应该是权利而不是特权。"],
        ["It was a privilege to meet such a great scientist.", "能见到这样一位伟大的科学家是一种荣幸。"]]},
    "c3-686": {"senses": ["adj. 有效的", "adj. 合理的，有根据的"], "exS": [
        ["Your passport is valid for another two years.", "你的护照还有两年有效期。"],
        ["She raised a valid point about the cost.", "她提出了一个关于成本的合理观点。"]]},
    "c3-690": {"senses": ["n. 目击者", "v. 目睹，见证"], "exS": [
        ["A witness saw the whole accident.", "一名目击者目睹了整起事故。"],
        ["The region has witnessed rapid economic growth.", "该地区见证了经济的快速增长。"]]},
    "c3-691": {"senses": ["adj. 公民的", "adj. 政府的，民事的"], "exS": [
        ["Voting is a basic civil right.", "投票是一项基本的公民权利。"],
        ["The civil service employs thousands of people.", "政府行政部门雇用了成千上万的人。"]]},
    "c3-719": {"senses": ["n. 副产品，衍生品", "adj. 衍生出的"], "exS": [
        ["The new product was a spin-off of their earlier research.", "这个新产品是他们早期研究的衍生品。"],
        ["The spin-off company focuses on solar energy.", "这家衍生公司专注于太阳能。"]]},
    "c3-742": {"senses": ["n. 能力，才能", "n. 全体教员", "n. 院，系"], "exS": [
        ["She has a great faculty for remembering names.", "她有很强的记名字能力。"],
        ["The faculty met to discuss the new course.", "全体教员开会讨论新课程。"],
        ["He studies in the faculty of science.", "他在理学院学习。"]]},
    "c3-745": {"senses": ["n. 表现", "n. 表演"], "exS": [
        ["Her performance in the exam was excellent.", "她在考试中表现出色。"],
        ["The band gave a great performance last night.", "乐队昨晚的表演非常精彩。"]]},
    "c3-748": {"senses": ["n. 询问，打听", "n. 调查"], "exS": [
        ["We received many inquiries about the new product.", "我们收到了许多关于新产品的询问。"],
        ["The government ordered an inquiry into the accident.", "政府下令对事故进行调查。"]]},
    "c3-751": {"senses": ["v. 推荐", "v. 建议"], "exS": [
        ["I can recommend a good restaurant near here.", "我可以推荐附近一家不错的餐厅。"],
        ["Doctors recommend taking regular exercise.", "医生建议进行规律锻炼。"]]},
    "c3-759": {"senses": ["n. 试验", "n. 审判"], "exS": [
        ["The new drug is still in clinical trial.", "这种新药仍在临床试验阶段。"],
        ["The trial of the accused will begin next week.", "对被告的审判将于下周开始。"]]},
    "c3-760": {"senses": ["n. 经验", "n. 经历"], "exS": [
        ["She has many years of experience in teaching.", "她有多年的教学经验。"],
        ["Travelling alone was a wonderful experience for me.", "独自旅行对我来说是一次美妙的经历。"]]},
    "c3-768": {"senses": ["n. 主题", "n. 科目，学科"], "exS": [
        ["The subject of the lecture was climate change.", "讲座的主题是气候变化。"],
        ["Maths is her favourite subject at school.", "数学是她在学校最喜欢的科目。"]]},
    "c3-779": {"senses": ["v. 按，压", "v. 敦促，催促", "n. 新闻界"], "exS": [
        ["Press the button to start the machine.", "按下按钮启动机器。"],
        ["They pressed the government to act quickly.", "他们敦促政府迅速采取行动。"],
        ["The press reported the story on the front page.", "新闻界在头版报道了这个事件。"]]},
    "c3-786": {"senses": ["n. 仪器，工具", "n. 乐器"], "exS": [
        ["The laboratory is full of scientific instruments.", "实验室里摆满了科学仪器。"],
        ["She can play several musical instruments.", "她会演奏好几种乐器。"]]},
    "c3-789": {"senses": ["adj. 虚拟的", "adj. 事实上的"], "exS": [
        ["Students can practise in a virtual laboratory.", "学生可以在虚拟实验室里练习。"],
        ["The country is under virtual military control.", "这个国家事实上处于军事控制之下。"]]},
}
