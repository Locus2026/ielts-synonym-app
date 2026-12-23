# -*- coding: utf-8 -*-
"""第1章 真正多义词的义项 + 义项级例句（离线生成）。
结构：{ word_id: {"senses": [义项1, 义项2, ...], "exS": [[en, zh], ...]} }
exS 与 senses 一一对应，每个义项 1 条例句。
仅收录「一词多义」语义明显区分的词；同义注释型（如 adjust=调整/使适合）不拆分，前端沿用原释义与例句。
"""
SENSE_EX = {
    "c1-002": {"senses": ["认出，识别", "承认", "意识到"], "exS": [
        ["She recognized her old classmate immediately in the crowd.", "她在人群中一眼就认出了老同学。"],
        ["The government finally recognized the need for reform.", "政府最终承认了改革的必要性。"],
        ["Few people recognize how serious the problem really is.", "很少有人意识到这个问题究竟有多严重。"]]},
    "c1-007": {"senses": ["家庭的", "国内的"], "exS": [
        ["Domestic chores take up most of her free time.", "家务活占据了她大部分空闲时间。"],
        ["Domestic flights are usually cheaper than international ones.", "国内航班通常比国际航班便宜。"]]},
    "c1-008": {"senses": ["测量", "估量"], "exS": [
        ["Scientists measure the temperature of the water every hour.", "科学家每小时测量一次水温。"],
        ["It is hard to measure the true value of a good education.", "很难估量优质教育的真正价值。"]]},
    "c1-027": {"senses": ["adj. 供替代的", "n. 替代品"], "exS": [
        ["We need to find an alternative route to avoid the traffic.", "我们需要找一条替代路线来避开拥堵。"],
        ["There is no alternative to hard work when it comes to success.", "就成功而言，勤奋没有任何替代品。"]]},
    "c1-035": {"senses": ["缺陷，缺点", "缺乏"], "exS": [
        ["The report points out the deficiency of the current system.", "这份报告指出了现行制度的缺陷。"],
        ["A deficiency of vitamin C can lead to illness.", "缺乏维生素 C 会导致疾病。"]]},
    "c1-046": {"senses": ["习俗，惯例", "传统手法"], "exS": [
        ["By convention, the bride wears white at the wedding.", "按照习俗，新娘在婚礼上穿白色礼服。"],
        ["The artist broke with convention and used bright colours.", "这位艺术家打破传统手法，采用了鲜艳的色彩。"]]},
    "c1-052": {"senses": ["慢性的", "长期性的"], "exS": [
        ["He suffers from a chronic back pain that never goes away.", "他患有挥之不去的慢性背痛。"],
        ["The city faces a chronic shortage of affordable housing.", "这座城市面临经济适用房的长期短缺。"]]},
    "c1-061": {"senses": ["独有的", "排外的", "专一的"], "exS": [
        ["The hotel has exclusive access to a private beach.", "这家酒店拥有通往私人海滩的专属通道。"],
        ["The club was criticized for being too exclusive.", "这家俱乐部因过于排外而受到批评。"],
        ["She is in an exclusive relationship with her partner.", "她与伴侣保持着专一的恋爱关系。"]]},
    "c1-064": {"senses": ["目击者，见证人", "见证"], "exS": [
        ["A witness saw the whole accident and called the police.", "一名目击者目睹了整起事故并报了警。"],
        ["The past decade has witnessed rapid technological change.", "过去十年见证了科技的飞速变革。"]]},
    "c1-066": {"senses": ["亏损", "损失，遗失"], "exS": [
        ["The company reported a huge loss for the second year running.", "这家公司连续第二年报告巨额亏损。"],
        ["The loss of his job came as a great shock to him.", "失业对他是个巨大的打击。"]]},
    "c1-074": {"senses": ["解决", "定居"], "exS": [
        ["The two sides settled the dispute through negotiation.", "双方通过谈判解决了争端。"],
        ["Many immigrants settled in this city in the last century.", "上个世纪许多移民在这座城市定居。"]]},
    "c1-076": {"senses": ["明确的，具体的", "特殊的，特定的"], "exS": [
        ["Please give me specific reasons for your decision.", "请给我你做出这个决定的具体理由。"],
        ["This medicine is for a specific type of infection.", "这种药是针对某一特定类型感染的。"]]},
    "c1-083": {"senses": ["能力，才能", "全体教员"], "exS": [
        ["She has a remarkable faculty for learning languages.", "她有着非凡的语言学习才能。"],
        ["The faculty met to discuss the new curriculum.", "全体教员开会讨论新课程。"]]},
    "c1-088": {"senses": ["外围的", "次要的"], "exS": [
        ["Peripheral areas of the city are less developed.", "城市的外围地区欠发达。"],
        ["That issue is peripheral to our main topic.", "那个问题对我们的主题来说是次要的。"]]},
    "c1-102": {"senses": ["查阅", "咨询，请教"], "exS": [
        ["You should consult a dictionary when you meet new words.", "遇到生词时你应该查阅词典。"],
        ["He consulted a doctor about his headaches.", "他因头痛去咨询了医生。"]]},
    "c1-103": {"senses": ["上级的", "优秀的，更好的"], "exS": [
        ["She reported the problem to her superior officer.", "她向上级军官报告了这个问题。"],
        ["This model is superior to the old one in every way.", "这款在各方面都优于旧款。"]]},
    "c1-109": {"senses": ["放弃", "遗弃"], "exS": [
        ["They had to abandon the plan due to lack of funds.", "由于资金不足，他们不得不放弃这个计划。"],
        ["The dog was abandoned by its owner on the street.", "这只狗被主人遗弃在街上。"]]},
    "c1-112": {"senses": ["保持，保留", "记住"], "exS": [
        ["It is important to retain a sense of humour in hard times.", "困难时期保持幽默感很重要。"],
        ["Students find it hard to retain so many facts at once.", "学生觉得很难一下子记住这么多事实。"]]},
    "c1-115": {"senses": ["侵蚀", "损害，削弱"], "exS": [
        ["The coast is slowly being eroded by the sea.", "海岸正被海水慢慢侵蚀。"],
        ["Inflation erodes the purchasing power of money.", "通货膨胀损害货币的购买力。"]]},
    "c1-116": {"senses": ["引起，导致", "引诱，诱使"], "exS": [
        ["Some drugs can induce serious side effects.", "某些药物会引起严重的副作用。"],
        ["Nothing could induce him to betray his friends.", "没有什么能引诱他背叛朋友。"]]},
    "c1-119": {"senses": ["平等的", "相等的", "胜任的"], "exS": [
        ["All people should be treated as equal before the law.", "所有人在法律面前都应被平等对待。"],
        ["Divide the cake into four equal parts.", "把蛋糕分成四等份。"],
        ["I am not equal to the task of leading such a big team.", "我无法胜任带领这么大一个团队的任务。"]]},
    "c1-120": {"senses": ["n. 拨款", "v. 授予"], "exS": [
        ["The project received a government grant of two million dollars.", "这个项目获得了政府两百万元的拨款。"],
        ["The university granted her a full scholarship.", "大学授予她全额奖学金。"]]},
    "c1-127": {"senses": ["过敏的", "对……极讨厌的"], "exS": [
        ["He is allergic to peanuts and must avoid them.", "他对花生过敏，必须避开。"],
        ["My father is allergic to any form of change.", "我父亲对任何形式的改变都极为反感。"]]},
    "c1-131": {"senses": ["排列，阵列", "大批，一系列"], "exS": [
        ["The soldiers stood in a neat array on the square.", "士兵们在广场上排成整齐的队列。"],
        ["The shop offers an array of fresh local products.", "这家店供应一系列新鲜的本地产品。"]]},
    "c1-132": {"senses": ["分配", "指派，委派"], "exS": [
        ["The teacher assigned a different task to each group.", "老师给每个小组分配了不同的任务。"],
        ["She was assigned to lead the new project.", "她被指派去负责这个新项目。"]]},
    "c1-133": {"senses": ["协会，联盟", "联系，关联"], "exS": [
        ["The association works to protect the rights of workers.", "该协会致力于保护工人的权益。"],
        ["There is a close association between diet and health.", "饮食与健康之间有着密切的联系。"]]},
    "c1-135": {"senses": ["当局，官方", "权威"], "exS": [
        ["The local authorities are responsible for road safety.", "地方当局负责道路安全。"],
        ["She is an authority on ancient history.", "她是古代史方面的权威。"]]},
    "c1-137": {"senses": ["承担", "忍受", "熊"], "exS": [
        ["Taxpayers will bear the cost of the new policy.", "纳税人将承担这项新政策的成本。"],
        ["I cannot bear the noise any longer.", "我再也无法忍受这种噪音了。"],
        ["A brown bear was seen near the forest.", "有人看到森林附近有一只棕熊。"]]},
    "c1-138": {"senses": ["损害，破坏", "枯萎"], "exS": [
        ["Unemployment can blight the lives of whole families.", "失业会毁掉整个家庭的生活。"],
        ["The frost blighted the young crops in the fields.", "霜冻使田里的幼苗枯萎了。"]]},
    "c1-139": {"senses": ["边界", "底线，界限"], "exS": [
        ["The river forms the boundary between the two countries.", "这条河构成两国的边界。"],
        ["The film pushes the boundary of what is acceptable on screen.", "这部电影突破了银幕上可接受的底线。"]]},
    "c1-147": {"senses": ["市民的，公民的", "市政的"], "exS": [
        ["Voting is an important civic duty.", "投票是一项重要的公民义务。"],
        ["The city built a new civic centre near the park.", "这座城市在公园附近新建了一座市政中心。"]]},
    "c1-149": {"senses": ["承诺", "义务，责任", "投入，致力"], "exS": [
        ["The government made a commitment to reduce pollution.", "政府做出了减少污染的承诺。"],
        ["Caring for children is a big commitment of time and energy.", "照顾孩子是一项耗费大量时间和精力的义务。"],
        ["Her commitment to teaching has never weakened.", "她对教学的投入从未减弱。"]]},
    "c1-150": {"senses": ["公共的，共用的", "公社的，集体的"], "exS": [
        ["The residents share a communal garden.", "居民们共用一个公共花园。"],
        ["They lived together in a communal farming system.", "他们一起生活在一个集体耕作制度下。"]]},
    "c1-151": {"senses": ["通勤", "减刑"], "exS": [
        ["She commutes two hours to work every day.", "她每天通勤两小时去上班。"],
        ["His prison sentence was commuted to five years.", "他的刑期被减为五年。"]]},
    "c1-153": {"senses": ["隐藏", "隐瞒"], "exS": [
        ["The thick fog concealed the top of the mountain.", "浓雾遮住了山顶。"],
        ["He tried to conceal the truth from his parents.", "他试图对父母隐瞒真相。"]]},
    "c1-154": {"senses": ["专心于", "集中，聚集"], "exS": [
        ["Please turn off the TV so I can concentrate on my work.", "请关掉电视，好让我专心工作。"],
        ["The population is concentrated in the big cities.", "人口集中在大城市。"]]},
    "c1-165": {"senses": ["碰撞", "崩溃", "暴跌"], "exS": [
        ["Two cars crashed at the crossing this morning.", "今早两辆汽车在十字路口相撞。"],
        ["The computer crashed and I lost all my work.", "电脑崩溃了，我的所有工作都丢了。"],
        ["Share prices crashed after the bad news.", "坏消息传出后股价暴跌。"]]},
    "c1-179": {"senses": ["指定，指派", "标出"], "exS": [
        ["The area was designated as a nature reserve.", "这个地区被指定为自然保护区。"],
        ["Blue lines on the map designate rivers.", "地图上的蓝线标示河流。"]]},
    "c1-182": {"senses": ["公开，披露", "揭露"], "exS": [
        ["The company disclosed its financial results yesterday.", "这家公司昨天披露了财务业绩。"],
        ["The report disclosed serious problems in the system.", "这份报告揭露了系统内严重的问题。"]]},
    "c1-188": {"senses": ["证明文件", "文献记录"], "exS": [
        ["You need the proper documentation to enter the country.", "入境需要相应的证明文件。"],
        ["There is little documentation about this ancient language.", "关于这种古代语言的文献记录很少。"]]},
    "c1-191": {"senses": ["戏剧的，戏剧化的", "激动人心的，引人注目的"], "exS": [
        ["The play had a dramatic ending that surprised everyone.", "这出戏有个出人意料的戏剧性结局。"],
        ["There has been a dramatic rise in house prices.", "房价出现了引人注目的上涨。"]]},
    "c1-197": {"senses": ["消除", "排除，淘汰"], "exS": [
        ["This cream can help eliminate dark spots on the skin.", "这种乳霜有助于消除皮肤上的色斑。"],
        ["Our team was eliminated in the first round.", "我们队在第一轮就被淘汰了。"]]},
    "c1-198": {"senses": ["难懂的，难捉摸的", "行踪隐秘的"], "exS": [
        ["The meaning of the poem remains elusive to many readers.", "这首诗的含义对许多读者来说仍然难以捉摸。"],
        ["The elusive thief was finally caught last night.", "那个行踪隐秘的小偷昨晚终于被抓住了。"]]},
    "c1-207": {"senses": ["证据", "迹象"], "exS": [
        ["There is strong evidence that exercise improves health.", "有充分证据表明锻炼能改善健康。"],
        ["The early signs show evidence of economic recovery.", "早期迹象显示出经济复苏的征兆。"]]},
    "c1-208": {"senses": ["进化", "发展，逐渐形成"], "exS": [
        ["Birds are believed to have evolved from dinosaurs.", "鸟类被认为是由恐龙进化而来的。"],
        ["The company has evolved into a global brand.", "这家公司已逐渐发展成一个全球品牌。"]]},
    "c1-209": {"senses": ["异常的", "特别出色的"], "exS": [
        ["The cold weather this year is quite exceptional.", "今年的寒冷天气相当异常。"],
        ["She showed exceptional talent in music at a young age.", "她年纪轻轻就表现出特别出色的音乐天赋。"]]},
    "c1-210": {"senses": ["疲惫的", "耗尽的"], "exS": [
        ["After the long journey, everyone was exhausted.", "长途旅行后，大家都疲惫不堪。"],
        ["The country's oil supplies are nearly exhausted.", "这个国家的石油供应几乎耗尽了。"]]},
    "c1-215": {"senses": ["n. 摘录", "v. 提取"], "exS": [
        ["She read an extract from her new novel at the event.", "她在活动上朗读了新小说的一段摘录。"],
        ["The oil is extracted from the seeds of the plant.", "这种油是从植物种子中提取出来的。"]]},
    "c1-222": {"senses": ["冰冻", "冻结"], "exS": [
        ["Water freezes at zero degrees Celsius.", "水在摄氏零度时结冰。"],
        ["The bank froze his account during the investigation.", "调查期间银行冻结了他的账户。"]]},
    "c1-223": {"senses": ["满足，履行", "实现，达成"], "exS": [
        ["The hotel tries to fulfil the needs of every guest.", "这家酒店努力满足每位客人的需求。"],
        ["She finally fulfilled her dream of becoming a doctor.", "她终于实现了成为医生的梦想。"]]},
    "c1-226": {"senses": ["形象的，生动的", "图解的"], "exS": [
        ["The report gives a graphic description of the accident.", "报告对事故做了生动的描述。"],
        ["The graphic design of the poster is very eye-catching.", "这张海报的平面设计非常醒目。"]]},
    "c1-230": {"senses": ["严酷的，恶劣的", "艰难的"], "exS": [
        ["The plants cannot survive in such a harsh climate.", "这些植物无法在如此严酷的气候中生存。"],
        ["He grew up in harsh conditions but never gave up.", "他在艰难的环境中长大，但从未放弃。"]]},
    "c1-239": {"senses": ["侵害，侵扰", "寄生于"], "exS": [
        ["Rats infested the old warehouse.", "老鼠侵扰了这座旧仓库。"],
        ["Fleas infest the fur of many animals.", "跳蚤寄生在许多动物的皮毛上。"]]},
    "c1-240": {"senses": ["安装", "分期付款", "连载的一期"], "exS": [
        ["The installation of the new software takes only a few minutes.", "新软件的安装只需几分钟。"],
        ["He bought the car and is paying for it in installments.", "他买了车，正以分期付款的方式支付。"],
        ["The novel was published in monthly installments.", "这部小说按月分期连载。"]]},
    "c1-242": {"senses": ["强烈的，剧烈的", "紧张的", "热情的"], "exS": [
        ["The intense heat made it impossible to work outside.", "酷热使人无法在户外工作。"],
        ["There is intense competition for places at the university.", "这所大学的入学名额竞争非常激烈。"],
        ["She is an intense and passionate teacher.", "她是一位充满热情的老师。"]]},
    "c1-248": {"senses": ["包含", "牵涉，使卷入"], "exS": [
        ["The job involves a lot of travelling.", "这份工作包含大量出差。"],
        ["Many people were involved in the decision.", "许多人被卷入这个决定之中。"]]},
    "c1-263": {"senses": ["v. 表明，显示", "adj. 明显的"], "exS": [
        ["His behaviour manifests a total lack of confidence.", "他的行为表明他完全缺乏自信。"],
        ["The problem became manifest only after the test.", "这个问题只有在测试之后才变得明显。"]]},
    "c1-265": {"senses": ["海产的，海生的", "航海的，海运的"], "exS": [
        ["The museum has a large collection of marine life.", "这家博物馆收藏了大量海洋生物。"],
        ["Marine transport is vital for global trade.", "海运对全球贸易至关重要。"]]},
    "c1-274": {"senses": ["主题，母题", "图形，花纹"], "exS": [
        ["Love is a central motif in many of his novels.", "爱情是他许多小说的中心主题。"],
        ["The carpet is decorated with a floral motif.", "这块地毯饰有花卉图案。"]]},
    "c1-276": {"senses": ["本国的，本土的", "土著的", "天然的", "天赋的"], "exS": [
        ["English is not his native language.", "英语不是他的母语。"],
        ["The native people have lived here for thousands of years.", "土著人已在这里生活了数千年。"],
        ["This plant is native to the tropical regions.", "这种植物是热带地区土生土长的。"],
        ["He has a native talent for drawing.", "他天生就有绘画的天赋。"]]},
    "c1-280": {"senses": ["n. 目标，目的", "adj. 客观的"], "exS": [
        ["The main objective of the course is to improve speaking.", "这门课的主要目标是提高口语。"],
        ["It is hard to stay objective when judging your own work.", "评判自己的工作时很难保持客观。"]]},
    "c1-290": {"senses": ["器官", "机构", "管风琴"], "exS": [
        ["The heart is a vital organ of the human body.", "心脏是人体重要的器官。"],
        ["The World Health Organization is an organ of the UN.", "世界卫生组织是联合国的一个机构。"],
        ["She plays the organ in church.", "她在教堂弹奏管风琴。"]]},
    "c1-293": {"senses": ["超过", "赶上"], "exS": [
        ["The number of mobile users has overtaken that of computer users.", "移动用户数量已超过电脑用户。"],
        ["She ran fast and soon overtook the other runners.", "她跑得很快，很快就赶上了其他选手。"]]},
    "c1-294": {"senses": ["使瘫痪", "使麻痹，使失去作用"], "exS": [
        ["The accident paralysed him from the waist down.", "那场事故使他腰部以下瘫痪。"],
        ["Fear of failure paralysed his ability to act.", "对失败的恐惧使他丧失了行动能力。"]]},
    "c1-297": {"senses": ["adj. 有耐心的，能容忍的", "n. 病人"], "exS": [
        ["She is always patient with her young students.", "她对年幼的学生总是很有耐心。"],
        ["The patient is recovering well after the operation.", "这位病人术后恢复良好。"]]},
    "c1-298": {"senses": ["n. 顶峰，顶点", "v. 达到顶峰"], "exS": [
        ["Mount Everest is the highest peak in the world.", "珠穆朗玛峰是世界最高峰。"],
        ["Traffic usually peaks during the morning rush hour.", "交通通常在早高峰时达到顶峰。"]]},
    "c1-299": {"senses": ["n. 许可证", "v. 允许"], "exS": [
        ["You need a permit to park in this area.", "在此区域停车需要许可证。"],
        ["The rules do not permit smoking indoors.", "规定不允许在室内吸烟。"]]},
    "c1-303": {"senses": ["身体的，肉体的", "物质的，有形的"], "exS": [
        ["Regular exercise improves physical health.", "规律锻炼能改善身体健康。"],
        ["The museum shows both the physical and digital forms of art.", "博物馆展示了艺术的物质与数字两种形态。"]]},
    "c1-307": {"senses": ["提出", "造成，构成", "姿势"], "exS": [
        ["The reporter posed a difficult question to the speaker.", "记者向演讲者提出了一个难题。"],
        ["The heavy rain poses a risk to the harvest.", "大雨对收成构成威胁。"],
        ["He adopted a relaxed pose for the camera.", "他对着镜头摆了个轻松的姿势。"]]},
    "c1-313": {"senses": ["私人的", "私有的", "私下的"], "exS": [
        ["This is my private phone number.", "这是我的私人电话号码。"],
        ["The land is private property.", "这块地是私有财产。"],
        ["They had a private meeting after the conference.", "会后他们举行了一次私下会面。"]]},
    "c1-316": {"senses": ["促进，推动", "推销，宣传"], "exS": [
        ["The government launched a plan to promote clean energy.", "政府启动了一项促进清洁能源的计划。"],
        ["The company spends millions to promote its new product.", "这家公司花费数百万元推销新产品。"]]},
    "c1-327": {"senses": ["指的是", "涉及，提及"], "exS": [
        ["The word 'equity' here refers to fairness.", "这里的“equity”一词指的是公平。"],
        ["The report refers to several earlier studies.", "这份报告提及了此前几项研究。"]]},
    "c1-329": {"senses": ["拒绝，排斥", "丢弃"], "exS": [
        ["The committee rejected his proposal.", "委员会拒绝了他的提议。"],
        ["Reject the damaged goods before they leave the factory.", "在出厂前丢弃损坏的货品。"]]},
    "c1-331": {"senses": ["宗教的", "虔诚的"], "exS": [
        ["The town is famous for its religious festivals.", "这座小镇以其宗教节日闻名。"],
        ["She comes from a deeply religious family.", "她来自一个非常虔诚的家庭。"]]},
    "c1-339": {"senses": ["阴凉处", "阴影，暗处"], "exS": [
        ["We sat in the shade to escape the hot sun.", "我们坐在阴凉处躲避烈日。"],
        ["The tree cast a long shade over the lawn.", "那棵树在草坪上投下长长的阴影。"]]},
    "c1-350": {"senses": ["物质", "实质，要旨"], "exS": [
        ["Salt is a natural substance found in the sea.", "盐是海水中发现的天然物质。"],
        ["The speech had little substance despite its length.", "这篇演讲尽管很长，却没什么实质内容。"]]},
    "c1-353": {"senses": ["抑制，压制", "隐瞒"], "exS": [
        ["The government tried to suppress the protest.", "政府试图压制这场抗议。"],
        ["He suppressed the fact that he had failed the exam.", "他隐瞒了自己考试不及格的事实。"]]},
    "c1-357": {"senses": ["症状", "征兆"], "exS": [
        ["Fever is a common symptom of the flu.", "发烧是流感的常见症状。"],
        ["The rising prices are a symptom of a bigger problem.", "物价上涨是更大问题的征兆。"]]},
    "c1-360": {"senses": ["adv. 自始至终", "prep. 贯穿，遍及"], "exS": [
        ["She stayed calm throughout the whole crisis.", "在整个危机中她始终保持冷静。"],
        ["The custom is common throughout the region.", "这一习俗在整个地区都很普遍。"]]},
    "c1-362": {"senses": ["v. 追溯", "n. 痕迹"], "exS": [
        ["The origins of the festival can be traced back to ancient times.", "这个节日的起源可以追溯到古代。"],
        ["The police found no trace of the missing child.", "警方没有发现失踪儿童的任何痕迹。"]]},
    "c1-364": {"senses": ["运输，运送", "经过，穿过"], "exS": [
        ["The goods were damaged in transit.", "货物在运输途中受损。"],
        ["Millions of birds pass through here in transit each year.", "每年有数百万只鸟经过这里。"]]},
    "c1-373": {"senses": ["暴力的", "猛烈的"], "exS": [
        ["Violent crime has fallen in recent years.", "近年来暴力犯罪有所下降。"],
        ["A violent storm destroyed many houses.", "一场猛烈的风暴摧毁了许多房屋。"]]},
    "c1-374": {"senses": ["看得见的", "明显的"], "exS": [
        ["The mountain is clearly visible from my window.", "从我窗口可以清楚地看见那座山。"],
        ["There has been a visible improvement in his work.", "他的工作有了明显的进步。"]]},
    "c1-010": {"senses": ["n. 硬币", "v. 创造（新词）"], "exS": [
        ["The coin rolled underneath the piano.", "硬币滚到了钢琴底下。"],
        ["The scientist coined the term 'global warming'.", "这位科学家创造了'全球变暖'这一说法。"]]},
    "c1-012": {"senses": ["v. 促使，激起", "adj. 迅速的，准时的", "n. 提示，提醒"], "exS": [
        ["The report prompted the government to take action.", "这份报告促使政府采取了行动。"],
        ["He was always prompt in arriving for work.", "他上班总是准时到达。"],
        ["The actor needed a prompt to remember his lines.", "那名演员需要提示才能记起台词。"]]},
    "c1-013": {"senses": ["v./n. 交换，交流", "n. 交易所"], "exS": [
        ["The two countries exchanged gifts at the ceremony.", "两国在仪式上互赠了礼物。"],
        ["The company is listed on the stock exchange.", "这家公司在证券交易所上市。"]]},
    "c1-056": {"senses": ["adj. 必要的，迫切的", "n. 祈使语气"], "exS": [
        ["It is imperative that we act at once.", "我们必须立即行动，这是当务之急。"],
        ["In 'Go away!' the verb is in the imperative.", "在'Go away!'中，动词用的是祈使语气。"]]},
    "c1-070": {"senses": ["adj. 主要的，首要的", "adj. 初级的，最初的", "adj. 原色的"], "exS": [
        ["The primary aim of the study is to reduce costs.", "这项研究的主要目的是降低成本。"],
        ["Children attend primary school from the age of five.", "孩子们从五岁起上小学。"],
        ["Red, blue and yellow are primary colours.", "红、蓝、黄是三原色。"]]},
    "c1-075": {"senses": ["v. 使复杂，使精巧", "v. 使老练，使世故"], "exS": [
        ["New technology has sophisticated the design of the machine.", "新技术使这台机器的设计变得更加精密复杂。"],
        ["Living abroad for years had sophisticated his tastes.", "多年旅居国外让他的品味变得老练。"]]},
    "c1-080": {"senses": ["adj. 周围的，附近的", "n. 环境"], "exS": [
        ["The surrounding villages were all affected by the flood.", "周围的村庄都受到了洪水的影响。"],
        ["The hotel is set in beautiful surroundings.", "这家旅馆坐落于优美的环境中。"]]},
    "c1-107": {"senses": ["n. 线索，提示", "n. 球杆"], "exS": [
        ["The actor missed his cue and came on too late.", "那名演员错过了提示，上场太晚了。"],
        ["He chalked the tip of his billiard cue.", "他给台球杆的杆头擦了擦粉。"]]},
    "c1-129": {"senses": ["n. 应用，运用", "n. 申请，申请表"], "exS": [
        ["The application of this theory has wide effects.", "这一理论的应用产生了广泛的影响。"],
        ["She filled in the application form carefully.", "她认真地填写了申请表。"]]},
    "c1-143": {"senses": ["n. 容量", "n. 能力"], "exS": [
        ["The theatre has a seating capacity of 2,000.", "这家剧院有2000个座位。"],
        ["She has the capacity to solve difficult problems.", "她有能力解决难题。"]]},
    "c1-161": {"senses": ["adj. 因情况而异的", "n. 代表团，小分队"], "exS": [
        ["The plan is contingent on the weather.", "这个计划视天气情况而定。"],
        ["A contingent of soldiers was sent to the area.", "一支士兵小分队被派往该地区。"]]},
    "c1-167": {"senses": ["n. 罪犯，犯人", "adj. 犯罪的，刑事的"], "exS": [
        ["The criminal was arrested by the police.", "那名罪犯被警方逮捕了。"],
        ["He specializes in criminal law.", "他专攻刑法。"]]},
    "c1-273": {"senses": ["v. 监控，监视", "n. 显示器", "n. 班长"], "exS": [
        ["Doctors monitor the patient's condition closely.", "医生密切监视病人的状况。"],
        ["The computer monitor is too small for me.", "这台电脑显示器对我来说太小了。"],
        ["He was elected monitor of the class.", "他被选为班长。"]]},
    "c1-275": {"senses": ["n. 模具", "n. 霉，霉菌", "v. 塑造，模制"], "exS": [
        ["The clay was pressed into a mould.", "黏土被压进模具里。"],
        ["There is mould growing on the cheese.", "奶酪上长了霉。"],
        ["The artist moulded the clay into a figure.", "艺术家把黏土塑造成一个人像。"]]},
    "c1-286": {"senses": ["adj. 冒犯的，无礼的", "n. 进攻，攻势"], "exS": [
        ["His remarks were deeply offensive to her.", "他的话深深地冒犯了她。"],
        ["The army launched a major offensive.", "军队发动了一次大规模进攻。"]]},
    "c1-306": {"senses": ["n. 情节", "v. 密谋，策划"], "exS": [
        ["The film has a complicated plot.", "这部电影情节复杂。"],
        ["They plotted to overthrow the government.", "他们密谋推翻政府。"]]},
    "c1-312": {"senses": ["adj. 迫切的，紧急的", "n. 按压，压榨"], "exS": [
        ["Dealing with poverty is the most pressing issue.", "解决贫困是最紧迫的问题。"],
        ["The pressing of the grapes takes place at harvest time.", "压榨葡萄在收获时节进行。"]]},
    "c1-346": {"senses": ["n. 大步，步幅", "v. 大步走", "n. 进展"], "exS": [
        ["He crossed the room in a few long strides.", "他几个大步就穿过了房间。"],
        ["She strode confidently onto the stage.", "她自信地大步走上舞台。"],
        ["The country has made great strides in education.", "该国在教育方面取得了巨大进步。"]]},
    "c1-359": {"senses": ["n. 术语", "n. 学期", "n. 期限，时期"], "exS": [
        ["'Photosynthesis' is a scientific term.", "'光合作用'是一个科学术语。"],
        ["The spring term starts in March.", "春季学期在三月份开始。"],
        ["The loan must be repaid within a fixed term.", "贷款必须在固定期限内偿还。"]]},
    "c1-361": {"senses": ["n. 通行费", "n. 伤亡人数"], "exS": [
        ["Drivers must pay a toll to cross the bridge.", "司机过桥必须缴纳通行费。"],
        ["The death toll from the earthquake continues to rise.", "地震的死亡人数仍在上升。"]]},
    "c1-369": {"senses": ["n. 制服", "adj. 统一的，一致的"], "exS": [
        ["Students must wear a school uniform.", "学生必须穿校服。"],
        ["The houses are built to a uniform standard.", "这些房子按统一的标准建造。"]]},
    "c1-372": {"senses": ["n. 风景，景色", "n. 观点，看法", "v. 观看，看待"], "exS": [
        ["The room has a wonderful view of the sea.", "这个房间能看到美丽的海景。"],
        ["In my view, the plan will not work.", "在我看来，这个计划行不通。"],
        ["We viewed the exhibition with great interest.", "我们饶有兴趣地参观了展览。"]]},
}
