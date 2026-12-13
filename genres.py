"""種類（ジャンル）の日本語。元データ（Overture Maps）の分類名 → 画面に出す言葉。

FINE は細かい分類（taxonomy.primary）、BASIC は大きい分類（basic_category）。細かい方を先に見る。
GROUP は、ジャンルの検索に出す大きなまとまり（画面のボタン）。ここに無い種類は、ジャンルの検索には出ない。
言葉は Claude が付けた。新しい分類が増えたら、この表に足す。
"""

FINE = {
    "japanese_restaurant": "和食", "restaurant": "飲食店", "italian_restaurant": "イタリアン", "chinese_restaurant": "中華料理",
    "sushi_restaurant": "寿司", "barbecue_restaurant": "焼肉", "ramen_restaurant": "ラーメン", "steakhouse": "ステーキ",
    "indian_restaurant": "インド料理", "french_restaurant": "フレンチ", "burger_restaurant": "ハンバーガー", "pizza_restaurant": "ピザ",
    "korean_restaurant": "韓国料理", "asian_restaurant": "アジア料理", "thai_restaurant": "タイ料理", "taiwanese_restaurant": "台湾料理",
    "seafood_restaurant": "海鮮料理", "chicken_restaurant": "鶏料理", "theme_restaurant": "飲食店", "diner": "食堂",
    "fast_food_restaurant": "ファストフード", "delicatessen": "惣菜店", "bakery": "パン屋", "dessert_shop": "スイーツ店",
    "candy_store": "菓子店", "ice_cream_shop": "アイスクリーム店", "tea_room": "喫茶店", "cafe": "カフェ", "coffee_shop": "カフェ",
    "smoothie_juice_bar": "ジューススタンド", "bar": "バー", "sake_bar": "居酒屋", "pub": "居酒屋", "lounge": "ラウンジ",
    "dance_club": "クラブ", "karaoke_venue": "カラオケ", "brewery": "醸造所",
    "convenience_store": "コンビニ", "grocery_store": "スーパー", "discount_store": "ディスカウント店", "warehouse_club_store": "大型店",
    "shopping_mall": "ショッピングモール", "shopping": "店舗", "clothing_store": "衣料品店", "mens_clothing_store": "衣料品店",
    "womens_clothing_store": "衣料品店", "shoe_store": "靴店", "eyewear_store": "眼鏡店", "jewelry_store": "宝飾店",
    "furniture_store": "家具店", "home_improvement_store": "ホームセンター", "hardware_store": "金物店", "building_supply_store": "建材店",
    "nursery_and_gardening_store": "園芸店", "electronics_store": "家電店", "mobile_phone_store": "携帯ショップ",
    "camera_and_photography_store": "カメラ店", "bookstore": "書店", "music_and_dvd_store": "CD・DVD店", "toy_store": "玩具店",
    "sporting_goods_store": "スポーツ用品店", "bike_store": "自転車店", "arts_crafts_and_hobby_store": "手芸・ホビー店",
    "flowers_and_gifts_store": "花・ギフト店", "souvenir_store": "土産店", "liquor_store": "酒店", "butcher_shop": "精肉店",
    "produce_store": "青果店", "farmers_market": "直売所", "second_hand_store": "リサイクル店", "pet_store": "ペット店",
    "beauty_supply_store": "化粧品店", "lottery_vendor": "宝くじ売場", "food_and_beverage_store": "食料品店",
    "pharmacy": "薬局", "drugstore": "ドラッグストア",
    "hospital": "病院", "doctors_office": "医院", "internal_medicine": "内科", "pediatric_clinic": "小児科", "orthopedics": "整形外科",
    "dermatology": "皮膚科", "ear_nose_and_throat": "耳鼻科", "dental_clinic": "歯科", "general_dentistry": "歯科",
    "vision_or_eye_care_clinic": "眼科", "optometry": "眼科", "outpatient_care_facility": "診療所", "veterinarian": "動物病院",
    "chiropractic": "整体", "acupuncture": "鍼灸院", "massage_therapy": "マッサージ", "naturopathic_medicine": "治療院",
    "nursing": "介護施設", "retirement_home": "老人ホーム", "medical_service_organization": "医療機関",
    "hair_salon": "美容室", "beauty_salon": "美容室", "barber": "理容室", "nail_salon": "ネイルサロン", "hair_removal": "脱毛サロン",
    "spa": "スパ", "personal_or_beauty_service": "美容", "laundromat": "コインランドリー", "dry_cleaning": "クリーニング店",
    "gas_station": "ガソリンスタンド", "fueling_station": "ガソリンスタンド", "parking": "駐車場", "auto_dealer": "自動車販売店",
    "used_auto_dealer": "中古車販売店", "motorcycle_dealer": "バイク販売店", "automotive_repair": "自動車整備",
    "automotive_service": "自動車サービス", "auto_parts_store": "カー用品店", "tire_dealer_and_repair": "タイヤ店",
    "car_rental_service": "レンタカー", "driving_school": "自動車教習所", "train_station": "駅", "bus_station": "バス停・バスターミナル",
    "atm": "ATM", "bank": "銀行", "bank_or_credit_union": "銀行", "credit_union": "信用金庫", "post_office": "郵便局",
    "package_locker": "宅配ロッカー", "freight_and_cargo_service": "運送会社", "insurance_agency": "保険代理店",
    "hotel": "ホテル", "inn": "旅館", "lodge": "ロッジ", "lodging": "宿泊施設", "hostel": "ゲストハウス", "bed_and_breakfast": "民宿",
    "resort": "リゾート", "campground": "キャンプ場", "onsen": "温泉", "hot_springs": "温泉",
    "park": "公園", "golf_course": "ゴルフ場", "driving_range": "ゴルフ練習場", "gym": "ジム", "yoga_studio": "ヨガ教室",
    "dance_studio": "ダンス教室", "ski_resort": "スキー場", "stadium_arena": "競技場", "baseball_field": "野球場",
    "soccer_field": "サッカー場", "tennis_court": "テニスコート", "hiking_trail": "登山道", "arcade": "ゲームセンター",
    "casino": "遊技場", "museum": "博物館", "history_museum": "資料館", "art_museum": "美術館", "art_gallery": "ギャラリー",
    "music_venue": "ライブ会場", "library": "図書館", "community_center": "公民館",
    "elementary_school": "小学校", "middle_school": "中学校", "high_school": "高校", "college_university": "大学",
    "preschool": "幼稚園・保育園", "day_care_preschool": "保育園", "school": "学校", "tutoring_service": "学習塾",
    "language_school": "語学教室", "music_school": "音楽教室", "specialty_school": "専門学校",
    "government_office": "役所", "town_hall": "役場", "police_station": "警察署", "funeral_service": "葬儀場",
    "buddhist_place_of_worship": "寺", "christian_place_of_worship": "教会", "historic_site": "史跡", "monument": "記念碑",
    "mountain": "山", "river": "川", "lake": "湖", "bridge": "橋", "farm": "農園",
    "real_estate_service": "不動産", "real_estate_agent": "不動産", "employment_agency": "人材紹介", "printing_service": "印刷",
    "rental_kiosk": "レンタル機", "photo_booth_rental": "証明写真機",
}

BASIC = {
    "restaurant": "飲食店", "casual_eatery": "飲食店", "fast_food_restaurant": "ファストフード", "food_and_drink": "飲食店",
    "food_service": "飲食店", "food_court": "フードコート", "food_truck_stand": "屋台", "cafe": "カフェ", "coffee_shop": "カフェ",
    "non_alcoholic_beverage_venue": "喫茶店", "smoothie_juice_bar": "ジューススタンド", "bar": "バー", "lounge": "ラウンジ",
    "alcoholic_beverage_venue": "居酒屋", "nightlife_venue": "ナイトスポット", "dance_club": "クラブ", "brewery": "醸造所",
    "winery": "ワイナリー", "distillery": "蒸留所", "adult_entertainment_venue": "風俗店",
    "convenience_store": "コンビニ", "food_and_beverage_store": "食料品店", "discount_store": "ディスカウント店",
    "warehouse_club_store": "大型店", "superstore": "大型店", "department_store": "百貨店", "shopping_mall": "ショッピングモール",
    "shopping": "店舗", "specialty_store": "専門店", "market": "市場", "farmers_market": "直売所",
    "fashion_and_apparel_store": "衣料品店", "hardware_home_and_garden_store": "ホームセンター", "electronics_store": "家電店",
    "sporting_goods_store": "スポーツ用品店", "flowers_and_gifts_store": "花・ギフト店", "books_music_and_video_store": "書店・CD店",
    "second_hand_store": "リサイクル店", "arts_crafts_and_hobby_store": "手芸・ホビー店", "toys_and_games_store": "玩具店",
    "personal_care_and_beauty_store": "化粧品店", "animal_and_pet_store": "ペット店", "office_supply_store": "文具店",
    "musical_instrument_and_pro_audio_store": "楽器店", "vehicle_parts_store": "カー用品店", "wholesaler": "卸売",
    "pharmacy_and_drug_store": "薬局",
    "hospital": "病院", "specialty_hospital": "病院", "emergency_department": "救急", "health_care": "医療",
    "medical_service": "医療", "specialized_health_care": "専門医院", "specialized_medical_facility": "医療施設",
    "primary_care_or_general_clinic": "医院", "outpatient_care_facility": "診療所", "pediatric_clinic": "小児科",
    "dental_clinic": "歯科", "vision_or_eye_care_clinic": "眼科", "behavioral_or_mental_health_clinic": "心療内科",
    "reproductive_perinatal_and_womens_care": "産婦人科", "surgery": "外科", "physical_medicine_and_rehabilitation": "リハビリ",
    "diagnostics_imaging_or_lab_service": "検査施設", "complementary_and_alternative_medicine": "治療院",
    "wellness_service": "健康サービス", "senior_living_facility": "老人ホーム", "animal_or_pet_service": "動物病院・ペット",
    "personal_or_beauty_service": "美容", "laundry_service": "クリーニング店", "family_service": "福祉施設",
    "social_or_community_service": "福祉施設", "psychic_advising": "占い",
    "gas_station": "ガソリンスタンド", "fueling_station": "ガソリンスタンド", "parking": "駐車場", "auto_dealer": "自動車販売店",
    "vehicle_dealer": "車両販売店", "automotive_service": "自動車サービス", "vehicle_service": "車両サービス",
    "train_station": "駅", "public_transit_facility_or_service": "交通機関", "taxi_or_ride_share_service": "タクシー",
    "airport": "空港", "travel_and_transportation": "交通", "travel_service": "旅行会社",
    "atm": "ATM", "bank_or_credit_union": "銀行", "financial_service": "金融", "shipping_or_delivery_service": "郵便・宅配",
    "rental_service": "レンタル", "recreational_equipment_rental": "レンタル", "storage_facility": "倉庫・トランクルーム",
    "hotel": "ホテル", "inn": "旅館", "lodging": "宿泊施設", "bed_and_breakfast": "民宿", "private_lodging": "貸別荘",
    "resort": "リゾート", "campground": "キャンプ場", "rv_park": "オートキャンプ場", "hot_springs": "温泉",
    "park": "公園", "national_park": "国立公園", "nature_reserve": "自然保護区", "garden": "庭園", "playground": "遊び場",
    "dog_park": "ドッグラン", "public_plaza": "広場", "golf_course": "ゴルフ場", "gym": "ジム", "fitness_studio": "フィットネス",
    "sport_or_fitness_facility": "スポーツ施設", "sports_and_recreation": "スポーツ施設", "sport_field": "運動場",
    "sport_court": "コート", "stadium_arena": "競技場", "swimming_pool": "プール", "skating_rink": "スケート場",
    "skate_park": "スケートパーク", "sport_or_recreation_club": "スポーツクラブ", "sport_league": "スポーツ団体",
    "sport_team": "スポーツ団体", "recreational_trail_or_path": "遊歩道",
    "arts_and_entertainment": "娯楽施設", "gaming_venue": "遊技場", "casino": "遊技場", "arcade": "ゲームセンター",
    "amusement_park": "遊園地", "zoo": "動物園", "aquarium": "水族館", "animal_attraction": "動物施設", "movie_theater": "映画館",
    "theatre_venue": "劇場", "performing_arts_venue": "ホール", "music_venue": "ライブ会場", "event_venue": "催事場",
    "fairgrounds": "催事場", "museum": "博物館", "art_gallery": "ギャラリー", "science_attraction": "科学館",
    "cultural_center": "文化施設", "arts_and_crafts_space": "工房", "library": "図書館", "community_center": "公民館",
    "elementary_school": "小学校", "middle_school": "中学校", "high_school": "高校", "college_university": "大学",
    "preschool": "幼稚園・保育園", "education": "教育施設", "educational_facility": "教育施設", "educational_service": "教育サービス",
    "place_of_learning": "学校", "campus_building": "校舎", "specialty_school": "専門学校", "tutoring_service": "学習塾",
    "research_institute": "研究所",
    "government_office": "役所", "government_department": "役所", "community_and_government": "公共施設",
    "police_station": "警察署", "fire_station": "消防署", "courthouse": "裁判所", "jail_or_prison": "刑務所",
    "military_site": "自衛隊施設", "military_base": "自衛隊施設", "public_utility": "公共設備", "public_restroom": "公衆トイレ",
    "public_fountain": "噴水", "water_utility_provider": "水道", "electric_utility_provider": "電力",
    "buddhist_place_of_worship": "寺", "christian_place_of_worship": "教会", "muslim_place_of_worship": "モスク",
    "religious_organization": "宗教施設", "religious_landmark": "宗教施設", "cemetery": "墓地",
    "historic_site": "史跡", "castle": "城", "monument": "記念碑", "sculpture_statue": "像", "street_art": "アート",
    "mountain": "山", "river": "川", "lake": "湖", "waterfall": "滝", "forest": "森", "canal": "水路", "bridge": "橋",
    "land_feature": "地形", "geographic_entities": "地名", "farm": "農園",
    "professional_service": "事業所", "corporate_or_business_office": "事務所", "b2b_service": "事業所",
    "b2b_office_and_professional_service": "事業所", "b2b_transportation_and_storage_service": "運送・倉庫",
    "b2b_industrial_and_machine_service": "工場", "b2b_energy_and_utility_service": "エネルギー", "manufacturer": "工場",
    "industrial_facility_or_service": "工場", "supplier_or_distributor": "卸売", "building_or_construction_service": "建設・工務店",
    "home_service": "住まいのサービス", "real_estate_service": "不動産", "condominium": "マンション", "design_service": "デザイン事務所",
    "technical_service": "技術サービス", "media_service": "メディア", "printing_service": "印刷", "radio_station": "放送局",
    "telecommunications_service": "通信", "legal_service": "法律事務所", "attorney_or_law_firm": "法律事務所",
    "security_service": "警備", "agricultural_service": "農業", "environmental_or_ecological_service": "環境サービス",
    "event_or_party_service": "催事サービス", "civic_organization": "団体", "political_organization": "政治団体",
    "labor_union": "労働組合", "youth_organization": "青少年団体",
}

# ジャンルの検索に出すまとまり（画面のボタンの順）。値は、上の表の言葉のうち、そのまとまりに入れる物
GROUP = {
    "コンビニ": ["コンビニ"],
    "ガソリンスタンド": ["ガソリンスタンド"],
    "駐車場": ["駐車場"],
    "飲食店": ["飲食店", "和食", "イタリアン", "中華料理", "寿司", "焼肉", "ラーメン", "ステーキ", "インド料理", "フレンチ", "ハンバーガー",
            "ピザ", "韓国料理", "アジア料理", "タイ料理", "台湾料理", "海鮮料理", "鶏料理", "食堂", "ファストフード", "フードコート"],
    "カフェ": ["カフェ", "喫茶店"],
    "スーパー": ["スーパー", "食料品店", "ディスカウント店", "大型店", "ショッピングモール", "百貨店"],
    "ドラッグストア": ["薬局", "ドラッグストア"],
    "病院": ["病院", "医院", "内科", "小児科", "整形外科", "皮膚科", "耳鼻科", "眼科", "診療所", "専門医院", "外科", "産婦人科", "救急"],
    "歯科": ["歯科"],
    "銀行・ATM": ["銀行", "信用金庫", "ATM"],
    "郵便局": ["郵便局"],
    "ホテル": ["ホテル", "旅館", "宿泊施設", "民宿", "ロッジ", "ゲストハウス", "リゾート"],
    "温泉": ["温泉", "スパ"],
    "駅": ["駅"],
    "公園": ["公園", "庭園", "遊び場"],
    "役所": ["役所", "役場", "警察署", "交番", "消防署", "公民館", "図書館", "裁判所", "公共施設"],
    "学校": ["小学校", "中学校", "高校", "大学", "専門学校", "学校", "幼稚園・保育園", "保育園"],
    "運動施設": ["体育館・運動施設", "競技場", "スポーツ施設"],
    "福祉施設": ["福祉施設", "老人ホーム", "介護施設"],
}


# 元データが「和食」「飲食店」とだけ分けている店を、名前の言葉で細かくする（上から順に当てはめる）
NAME_HINT = [
    ("ラーメン", ["ラーメン", "らーめん", "らあめん", "拉麺", "麺屋", "麺処", "中華そば", "つけ麺"]),
    ("焼肉", ["焼肉", "焼き肉", "やきにく", "ホルモン"]),
    ("寿司", ["寿司", "鮨", "すし", "寿し"]),
    ("うどん・そば", ["うどん", "そば", "蕎麦"]),
    ("居酒屋", ["居酒屋", "酒場", "酒処"]),
    ("カレー", ["カレー"]),
    ("とんかつ", ["とんかつ", "かつや", "かつ丼"]),
    ("牛丼・定食", ["すき家", "吉野家", "松屋", "定食", "食堂"]),
]
for _g in ("うどん・そば", "居酒屋", "カレー", "とんかつ", "牛丼・定食"):
    GROUP["飲食店"].append(_g)
# 元データの種類が合っていない公共の施設（例: 中学校が「高校」）を、名前の言葉で直す
_SCHOOL_LABELS = {"小学校", "中学校", "高校", "学校", "校舎", "大学", "専門学校", "幼稚園・保育園", "保育園", "施設", "事業所", "公共施設"}
_PUBLIC_LABELS = {"施設", "公共施設", "役所", "役場", "事業所", "福祉施設", "スポーツ施設", "公民館", "催事サービス", "ジム", "競技場",
                  "ライブ会場", "文化施設", "ホール", "警察署", "消防署", "図書館", "店舗", "団体", "学校", "老人ホーム", "介護施設"}
_NOT_PRIVATE_GYM = ("フィットネス", "ジム", "ゴルフ", "スイミングスクール", "ヨガ", "ダンス", "カーブス", "エニタイム", "パーソナル")
SCHOOL_NAME = [  # 上から順に当てはめる
    ("専門学校", ("専門学校",)), ("幼稚園・保育園", ("幼稚園", "保育所", "保育園", "こども園", "子ども園")),
    ("中学校", ("中学校", "中等教育学校")), ("小学校", ("小学校",)), ("高校", ("高等学校", "高校")),
    ("大学", ("大学校", "大学院", "短期大学", "大学")),
]
PUBLIC_NAME = [  # 上から順に当てはめる（名前に言葉があるとき）
    ("消防署", ("消防署", "消防本部", "消防分署", "消防局")), ("交番", ("交番", "駐在所")), ("警察署", ("警察署",)),
    ("図書館", ("図書館",)), ("公民館", ("公民館",)), ("裁判所", ("裁判所",)),
    ("役所", ("市役所", "区役所", "町役場", "村役場", "役場", "支所", "出張所", "行政センター", "総合支所")),
    ("体育館・運動施設", ("体育館", "武道館", "運動公園", "運動場", "運動広場", "競技場", "野球場", "球場", "体育センター", "スポーツセンター", "スポーツ広場", "アリーナ", "プール")),
    ("福祉施設", ("福祉会館", "福祉センター", "保健センター", "福祉施設", "老人福祉", "児童館", "子育て支援")),
    ("文化施設", ("文化会館", "市民会館", "公会堂", "文化センター", "文化ホール")),
]


PUBLIC_LABELS = {"役所", "役場", "警察署", "交番", "消防署", "公民館", "図書館", "裁判所", "公共施設", "小学校", "中学校", "高校", "大学", "専門学校",
                 "学校", "幼稚園・保育園", "保育園", "体育館・運動施設", "福祉施設", "文化施設", "病院"}


def refine(lab: str, name: str) -> str:
    if lab in _SCHOOL_LABELS and "学校" in name or lab in _SCHOOL_LABELS and any(w in name for w in ("幼稚園", "保育", "こども園", "大学", "高校")):
        if "自動車" not in name and "予備校" not in name and "学習塾" not in name:
            for out, words in SCHOOL_NAME:
                if any(w in name for w in words):
                    return out
    if lab in _PUBLIC_LABELS:
        if lab in ("スポーツ施設", "ジム", "競技場", "店舗", "施設", "事業所") and any(w in name for w in _NOT_PRIVATE_GYM):
            return lab
        for out, words in PUBLIC_NAME:
            if any(w in name for w in words):
                return out
    return lab


LABEL_TO_GROUP = {label: g for g, labels in GROUP.items() for label in labels}


def label(tax, basic, name=""):
    """細かい分類 → 大きい分類 → 「施設」の順に、日本語の種類を決める"""
    lab = FINE.get(tax or "") or BASIC.get(basic or "") or "施設"
    lab = refine(lab, name)
    if lab in ("和食", "飲食店"):
        for hint, words in NAME_HINT:
            if any(w in name for w in words):
                return hint
    return lab


def group(lab):
    return LABEL_TO_GROUP.get(lab, "")
