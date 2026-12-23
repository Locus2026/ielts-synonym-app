# -*- coding: utf-8 -*-
"""第2章 真正多义词的义项 + 义项级例句（离线生成）。"""
SENSE_EX = {
    "c2-009": {"senses": ["占（比例）", "解释", "负有责任"], "exS": [
        ["Exports account for about 30 percent of the country's economy.", "出口约占该国经济的百分之三十。"],
        ["How do you account for the sudden drop in sales?", "你如何解释销售额的突然下滑？"],
        ["The driver must account for the damage caused by the accident.", "司机必须对这起事故造成的损失负责。"]]},
    "c2-015": {"senses": ["起源，发源", "引起，导致"], "exS": [
        ["The custom originated in ancient China.", "这一习俗起源于中国古代。"],
        ["The fire originated from a short circuit in the kitchen.", "这场火灾是由厨房的一次短路引起的。"]]},
    "c2-016": {"senses": ["促成，导致", "捐助，贡献"], "exS": [
        ["Regular exercise contributes to better health.", "规律锻炼有助于改善健康。"],
        ["Many people contributed money to the disaster fund.", "许多人向赈灾基金捐了款。"]]},
    "c2-017": {"senses": ["v. 把……归因于", "n. 属性，特征"], "exS": [
        ["She attributes her success to hard work and patience.", "她把自己的成功归因于努力和耐心。"],
        ["Patience is an essential attribute of a good teacher.", "耐心是一位好老师必备的特质。"]]},
    "c2-025": {"senses": ["v. 产生，带来", "v. 屈服，让步", "n. 产量"], "exS": [
        ["The new policy yielded good results within a year.", "新政策在一年内产生了良好的效果。"],
        ["The rebels refused to yield to the government's demands.", "叛乱者拒绝向政府的要求屈服。"],
        ["This year's wheat yield is higher than last year's.", "今年的小麦产量高于去年。"]]},
    "c2-039": {"senses": ["prep. 鉴于，考虑到", "adj. 特定的"], "exS": [
        ["Given the bad weather, the match was cancelled.", "考虑到恶劣的天气，比赛被取消了。"],
        ["Students must complete the task within a given time.", "学生必须在给定的时间内完成任务。"]]},
    "c2-055": {"senses": ["n. 特性，性质", "n. 财产，地产"], "exS": [
        ["Elasticity is a special property of rubber.", "弹性是橡胶的一种特殊性质。"],
        ["He owns a large property on the coast.", "他在海边拥有一处很大的房产。"]]},
    "c2-057": {"senses": ["n. 性质，特征", "n. 质量"], "exS": [
        ["Honesty is a quality that employers value highly.", "诚实是雇主非常看重的一种品质。"],
        ["The quality of the air in the city has improved.", "这座城市的空气质量有所改善。"]]},
    "c2-078": {"senses": ["v. 估量，衡量", "n. 措施"], "exS": [
        ["It is hard to measure the impact of the new law.", "很难衡量这项新法律的影响。"],
        ["The government took strong measures to control prices.", "政府采取了强有力的措施来控制物价。"]]},
    "c2-081": {"senses": ["v. 评价，评定", "n. 比率，率"], "exS": [
        ["Critics rated the film as one of the year's best.", "评论家把这部电影评为年度最佳之一。"],
        ["The unemployment rate fell to its lowest level in years.", "失业率降到了多年来的最低水平。"]]},
    "c2-094": {"senses": ["n. 必要，必需", "n. 必需品"], "exS": [
        ["There is no necessity to buy a new computer now.", "现在没有必要买一台新电脑。"],
        ["Food and water are the basic necessities of life.", "食物和水是生活的基本必需品。"]]},
    "c2-097": {"senses": ["adj. 关键的，紧要的", "adj. 批评的"], "exS": [
        ["Timing is critical to the success of the project.", "时机对这个项目的成功至关重要。"],
        ["The report was critical of the government's slow response.", "这份报告批评了政府的迟缓反应。"]]},
    "c2-101": {"senses": ["n. 焦点，重点", "v. 聚焦，集中"], "exS": [
        ["The main focus of the research is climate change.", "这项研究的主要焦点是气候变化。"],
        ["Please focus your attention on the task at hand.", "请把注意力集中在手头的任务上。"]]},
    "c2-110": {"senses": ["v. 使增长，促进", "n. 增长，提高"], "exS": [
        ["The new road will boost trade in the region.", "这条新公路将促进该地区的贸易。"],
        ["The tax cut gave a boost to consumer spending.", "减税推动了消费支出增长。"]]},
    "c2-135": {"senses": ["v. 盛行，普遍", "v. 战胜，占上风"], "exS": [
        ["This belief still prevails in many rural areas.", "这种观念在许多农村地区仍然盛行。"],
        ["Justice will prevail over evil in the end.", "正义终将战胜邪恶。"]]},
    "c2-152": {"senses": ["v. 限制，约束", "v. 强制，迫使"], "exS": [
        ["Lack of funds constrained the growth of the company.", "资金不足限制了公司的发展。"],
        ["The law constrains companies to reduce pollution.", "法律强制企业减少污染。"]]},
    "c2-162": {"senses": ["v. 否认", "v. 拒绝"], "exS": [
        ["He denied that he had taken the money.", "他否认自己拿了那笔钱。"],
        ["The committee denied his request for more time.", "委员会拒绝了他要求更多时间的请求。"]]},
    "c2-168": {"senses": ["n. 损失，遗失", "n. 亏损"], "exS": [
        ["The loss of her sight changed her life completely.", "失明彻底改变了她的人生。"],
        ["The company suffered a heavy loss last year.", "这家公司去年遭受了严重亏损。"]]},
    "c2-185": {"senses": ["adj. 老练的，精于世故的", "adj. 复杂巧妙的"], "exS": [
        ["She is a sophisticated woman who has travelled widely.", "她是个见多识广、十分老练的女性。"],
        ["The machine uses a highly sophisticated control system.", "这台机器采用了极其复杂的控制系统。"]]},
    "c2-190": {"senses": ["n. 障碍，困难", "n. 跨栏（赛跑）"], "exS": [
        ["Finding a job was the first hurdle he had to overcome.", "找工作是他必须克服的第一道障碍。"],
        ["She won the gold medal in the 100-metre hurdles.", "她赢得了100米跨栏的金牌。"]]},
    "c2-192": {"senses": ["n. 危险，风险", "v. 冒险"], "exS": [
        ["Smoking greatly increases the risk of heart disease.", "吸烟大大增加患心脏病的风险。"],
        ["He risked his life to save the drowning child.", "他冒着生命危险去救那个溺水的孩子。"]]},
    "c2-218": {"senses": ["v. 欣赏，赏识", "v. 感激"], "exS": [
        ["You cannot fully appreciate the music until you hear it live.", "只有现场听过，你才能真正欣赏这首乐曲。"],
        ["I really appreciate your help with the project.", "我非常感激你对这个项目的帮助。"]]},
    "c2-230": {"senses": ["n. 同情", "n. 赞同，支持"], "exS": [
        ["She expressed deep sympathy for the victims of the flood.", "她对洪灾灾民表示了深切的同情。"],
        ["The workers went on strike in sympathy with their colleagues.", "工人们罢工以声援他们的同事。"]]},
    "c2-248": {"senses": ["n. 仔细检查", "n. 监督，审查"], "exS": [
        ["The figures will not stand up to close scrutiny.", "这些数字经不起仔细推敲。"],
        ["Public spending is under constant scrutiny by the media.", "公共开支一直受到媒体的监督。"]]},
    "c2-280": {"senses": ["v. 假定，假设", "v. 承担"], "exS": [
        ["Let us assume that the report is accurate.", "我们假定这份报告是准确的。"],
        ["She will assume responsibility for the whole department.", "她将承担整个部门的责任。"]]},
    "c2-281": {"senses": ["v. 推测，猜测", "v. 投机"], "exS": [
        ["Scientists can only speculate about the cause of the disease.", "科学家只能推测这种疾病的成因。"],
        ["He speculated in oil and made a large fortune.", "他投机石油生意，赚了一大笔钱。"]]},
    "c2-300": {"senses": ["adj. 戏剧性的", "adj. 突然的，巨大的", "adj. 引人注目的"], "exS": [
        ["The story has a dramatic and unexpected ending.", "这个故事有一个戏剧性又出人意料的结局。"],
        ["There has been a dramatic rise in food prices.", "食品价格出现了急剧的上涨。"],
        ["The contrast between the two photos is quite dramatic.", "这两张照片的对比十分引人注目。"]]},
    "c2-321": {"senses": ["n. 通道，进入权", "n. 机会，使用权"], "exS": [
        ["The only access to the village is by boat.", "进入这个村庄的唯一通道是乘船。"],
        ["All students have free access to the library.", "所有学生都可以免费使用图书馆。"]]},
    "c2-324": {"senses": ["n. 吸引力，魅力", "n. 上诉，申诉"], "exS": [
        ["The seaside resort holds great appeal for tourists.", "这个海滨度假胜地对游客极具吸引力。"],
        ["He lost the case but has decided to appeal.", "他输了官司，但已决定上诉。"]]},
    "c2-325": {"senses": ["v. 忍受", "v. 承担"], "exS": [
        ["I cannot bear the noise from the building site.", "我无法忍受工地传来的噪音。"],
        ["Who will bear the cost of repairing the damage?", "谁将承担修复损坏的费用？"]]},
    "c2-330": {"senses": ["v. 暴露，使接触", "v. 揭露，揭发"], "exS": [
        ["The workers were exposed to dangerous chemicals.", "工人们接触到了危险的化学品。"],
        ["The newspaper exposed the corruption in the government.", "报纸揭露了政府内部的腐败。"]]},
    "c2-340": {"senses": ["n. 承诺，许诺", "n. 责任，义务"], "exS": [
        ["The government made a firm commitment to cut taxes.", "政府做出了减税的坚定承诺。"],
        ["Raising a child is a serious commitment.", "抚养孩子是一项重大的责任。"]]},
    "c2-344": {"senses": ["adj. 强烈的，剧烈的", "adj. 紧张的"], "exS": [
        ["The intense heat made it impossible to sleep.", "酷热使人无法入睡。"],
        ["The competition for university places is intense.", "大学入学名额的竞争非常激烈。"]]},
    "c2-349": {"senses": ["n. 运输，运送", "v. 经过，穿过"], "exS": [
        ["The goods were damaged while in transit.", "货物在运输途中受损。"],
        ["Thousands of ships transit the canal every year.", "每年有数千艘船穿过这条运河。"]]},
    "c2-002": {"senses": ["n. 球门", "n. 目标，目的"], "exS": [
        ["He kicked the ball into the goal.", "他一脚把球踢进了球门。"],
        ["Her main goal is to become a doctor.", "她的主要目标是成为一名医生。"]]},
    "c2-006": {"senses": ["n. 原因，起因", "n. 事业，奋斗目标"], "exS": [
        ["The police are trying to find the cause of the fire.", "警方正在调查这场火灾的原因。"],
        ["He devoted his life to a noble cause.", "他把一生奉献给了一项崇高的事业。"]]},
    "c2-019": {"senses": ["n. 茎，干", "v. 源于，由……造成"], "exS": [
        ["The plant has a long thin stem.", "这种植物有细长的茎。"],
        ["Many of the problems stem from poor planning.", "许多问题源于计划不周。"]]},
    "c2-022": {"senses": ["v. 生产，产生", "n. 农产品"], "exS": [
        ["The factory produces cars for export.", "这家工厂生产出口汽车。"],
        ["We sell only fresh local produce.", "我们只出售新鲜的本地农产品。"]]},
    "c2-023": {"senses": ["v. 促使，导致", "adj. 迅速的，准时的"], "exS": [
        ["The accident prompted a review of safety rules.", "这起事故促使人们重新审视安全规则。"],
        ["He was always prompt in arriving for work.", "他上班总是准时到达。"]]},
    "c2-024": {"senses": ["v. 引发，触发", "n. 扳机，诱因"], "exS": [
        ["The smoke triggered the fire alarm.", "烟雾触发了火警。"],
        ["Stress may act as a trigger for these illnesses.", "压力也许是引发这些疾病的一个诱因。"]]},
    "c2-035": {"senses": ["conj. 因为，由于", "prep. 自从"], "exS": [
        ["Since you are tired, you should rest.", "既然你累了，就该休息。"],
        ["We've lived here since 1994.", "自1994年以来我们一直住在这里。"]]},
    "c2-044": {"senses": ["v. 转变，改变", "n. 开关"], "exS": [
        ["She switched to a new career.", "她转行从事了新的职业。"],
        ["He flicked the switch to turn on the light.", "他按了一下开关把灯打开。"]]},
    "c2-048": {"senses": ["v. 转移，调动", "n. 转会，转移"], "exS": [
        ["She was transferred to the head office.", "她被调到了总部。"],
        ["It was his first goal since his transfer from Chelsea.", "这是他转会离开切尔西后进的第一个球。"]]},
    "c2-049": {"senses": ["v. 修理，修补", "v. 改正，修正"], "exS": [
        ["Could you mend my bike for me?", "你能帮我修一下自行车吗？"],
        ["They tried to mend the relationship between the two countries.", "他们努力修复两国之间的关系。"]]},
    "c2-072": {"senses": ["adv. 宁愿", "adv. 相反，而是"], "exS": [
        ["I would rather stay at home than go out.", "我宁愿待在家里也不愿出门。"],
        ["The problem is not a lack of money, but rather a lack of time.", "问题不是缺钱，而是缺时间。"]]},
    "c2-082": {"senses": ["n. 军衔，等级", "v. 评级，排名"], "exS": [
        ["He rose to the rank of general.", "他升至将级军官。"],
        ["The school is ranked among the best in the country.", "这所学校被评为全国最好的学校之一。"]]},
    "c2-086": {"senses": ["adj. 最重要的，主要的", "n. 校长"], "exS": [
        ["The principal reason for the delay was bad weather.", "延误的主要原因是恶劣天气。"],
        ["The principal spoke at the school assembly.", "校长在学校集会上讲话。"]]},
    "c2-087": {"senses": ["adj. 首要的，主要的", "adj. 初级的", "adj. 原色的"], "exS": [
        ["The primary aim of the study is to reduce costs.", "这项研究的主要目的是降低成本。"],
        ["Children attend primary school from the age of five.", "孩子们从五岁起上小学。"],
        ["Red, blue and yellow are primary colours.", "红、蓝、黄是三原色。"]]},
    "c2-102": {"senses": ["v. 磨尖，削尖", "v. 加强，加深"], "exS": [
        ["He sharpened the knife before cutting the meat.", "他切肉前先把刀磨快。"],
        ["The debate sharpened people's awareness of the issue.", "这场辩论加深了人们对这个问题的认识。"]]},
    "c2-103": {"senses": ["v. 突出，强调", "n. 亮点，最精彩的部分"], "exS": [
        ["The report highlights the need for change.", "报告强调了变革的必要性。"],
        ["The highlight of the trip was visiting the ancient temple.", "这次旅行最精彩的部分是参观古庙。"]]},
    "c2-104": {"senses": ["v. 在……下划线", "v. 强调，突出"], "exS": [
        ["Please underline the key words in the text.", "请在文中关键词下面划线。"],
        ["The incident underlines the need for stricter rules.", "这一事件凸显了制定更严格规则的必要性。"]]},
    "c2-108": {"senses": ["v. 保护，守卫", "n. 防护装置，警卫"], "exS": [
        ["Soldiers guard the palace day and night.", "士兵日夜守卫着宫殿。"],
        ["Make sure the guard is in place before using the machine.", "使用机器前要确保防护装置到位。"]]},
    "c2-119": {"senses": ["n. 援助，帮助", "v. 促进，有助于"], "exS": [
        ["The country sent food aid to the flood victims.", "该国向洪灾灾民送去了粮食援助。"],
        ["The new policy will aid economic growth.", "新政策将有助于经济增长。"]]},
    "c2-136": {"senses": ["v. 衰退，减少", "v. 谢绝，婉拒"], "exS": [
        ["The number of smokers has declined in recent years.", "近年来吸烟人数有所下降。"],
        ["She declined the invitation politely.", "她礼貌地谢绝了邀请。"]]},
    "c2-180": {"senses": ["n. 难题，谜", "v. 使困惑"], "exS": [
        ["The puzzle took me hours to solve.", "这道难题花了我好几个小时才解开。"],
        ["His strange behaviour puzzled everyone.", "他奇怪的行为让所有人都感到困惑。"]]},
    "c2-200": {"senses": ["n. 惊恐，忧虑", "n. 闹钟，警报"], "exS": [
        ["She felt a sudden alarm when she saw the fire.", "看到大火她突然感到惊恐。"],
        ["I set the alarm clock for seven o'clock.", "我把闹钟定在七点。"]]},
    "c2-207": {"senses": ["v. 解决", "n. 决心"], "exS": [
        ["The two sides are trying to resolve the dispute.", "双方正努力解决争端。"],
        ["Nothing could weaken his resolve to succeed.", "什么也不能削弱他成功的决心。"]]},
    "c2-209": {"senses": ["n. 妥协，折中", "v. 损害，危及"], "exS": [
        ["Both sides made compromises to reach a deal.", "双方都做出妥协以达成协议。"],
        ["I refuse to compromise my principles.", "我拒绝在原则上妥协。"]]},
    "c2-212": {"senses": ["v. 弥补，补偿", "v. 编造，虚构", "v. 组成，构成"], "exS": [
        ["He worked extra hours to make up the lost time.", "他加班来弥补损失的时间。"],
        ["The teacher asked the students to make up a story.", "老师让学生们编一个故事。"],
        ["Women make up half of the workforce.", "女性占劳动力的一半。"]]},
    "c2-219": {"senses": ["adj. 满足的，满意的", "n. 内容"], "exS": [
        ["I'm perfectly content just to lie in the sun.", "我在阳光下躺着就感到非常满足。"],
        ["The content of the book is excellent.", "这本书的内容很出色。"]]},
    "c2-226": {"senses": ["n. 病人", "adj. 有耐心的"], "exS": [
        ["The patient made a rapid recovery.", "病人很快恢复了健康。"],
        ["Please be patient while the page loads.", "页面加载时请耐心等待。"]]},
    "c2-247": {"senses": ["n. 谨慎，小心", "v. 警告，告诫"], "exS": [
        ["You should treat the information with caution.", "你应当谨慎对待这些信息。"],
        ["The police cautioned drivers about the icy roads.", "警方警告司机注意结冰的路面。"]]},
    "c2-261": {"senses": ["v. 反对", "n. 目标，物体"], "exS": [
        ["Many people object to the new plan.", "许多人反对这个新计划。"],
        ["Her sole object in life is to become a travel writer.", "她人生的唯一目标就是当一名游记作家。"]]},
    "c2-273": {"senses": ["v. 忽视，忽略", "v. 俯瞰，俯视"], "exS": [
        ["It is easy to overlook small mistakes.", "小错误容易被忽视。"],
        ["The hotel room overlooks the sea.", "这个酒店房间俯瞰大海。"]]},
    "c2-278": {"senses": ["adj. 冒犯的，无礼的", "n. 进攻，攻势"], "exS": [
        ["His remarks were deeply offensive.", "他的话十分无礼。"],
        ["The army launched a major offensive.", "军队发动了一次大规模进攻。"]]},
    "c2-285": {"senses": ["v. 引用，引述", "n. 报价"], "exS": [
        ["He quoted a line from a famous poem.", "他引用了一首名诗中的一句。"],
        ["We'll send you a quote for the work.", "我们会给你发一份这项工作的报价。"]]},
    "c2-337": {"senses": ["v. 追踪，跟踪", "n. 小道，路径", "n. 轨道"], "exS": [
        ["The police tracked the suspect to his home.", "警方追踪嫌疑人到了他的住所。"],
        ["We walked along a narrow track through the forest.", "我们沿着一条穿过森林的小路行走。"],
        ["The train runs along the track.", "火车沿着轨道行驶。"]]},
    "c2-338": {"senses": ["v. 重新开始，继续", "n. 简历"], "exS": [
        ["The talks will resume next week.", "会谈将于下周恢复。"],
        ["She sent her resume to several companies.", "她把简历寄给了几家公司。"]]},
    "c2-341": {"senses": ["n. 约会，约定", "n. 订婚"], "exS": [
        ["I have a dinner engagement tonight.", "我今晚有晚餐约会。"],
        ["They announced their engagement last month.", "他们上个月宣布了订婚。"]]},
}
