// 기술 스택: 순수 데이터 파일(전역 siteContent). 안내 항목(guide)·공식 확인 내용(libraryDetails)·
// 인터뷰를 3개 언어로 담고, app.js가 이 데이터를 읽어 서류철과 책 쪽을 그린다.
// 공개 동의를 받은 자료만 입력하세요. 영상과 자막 경로는 index.html 기준입니다.
const siteContent = {
  guide: [
    {
      id: 'packing', chapter: 'before', group: 'support', source: 'study', url: 'https://www.studyinkorea.go.kr/ko/life/immigration.do',
      keywords: ['출국', '준비물', '짐', '여권', '持ち物', '出発', 'パスポート', 'packing', 'checklist', 'departure'],
      ko: ['여권과 출국 준비물', '공항에서 바로 꺼낼 수 있도록 서류를 한곳에 챙기세요.', '여권, 비자 관련 서류, 입학허가서, 항공권을 기내에 들고 타는 가방에 넣어 두세요. 머무를 곳의 주소와 학교 연락처는 인터넷 없이도 확인할 수 있게 저장해 두세요.'],
      ja: ['パスポートと出発の持ち物', '空港で出せるよう、大事な書類をまとめておきましょう。', 'パスポート、ビザ関連書類、入学許可書、航空券は機内持ち込みのかばんへ。滞在先の住所と大学の連絡先は、通信がなくても見られる形で保存しておきましょう。'],
      en: ['Passport and packing', 'Keep essential documents together so you can reach them at the airport.', 'Put your passport, visa documents, admission letter, and ticket in your carry-on. Save your accommodation address and university contact details somewhere you can access offline.'],
    },
    {
      id: 'arrival-card', chapter: 'before', group: 'support', source: 'immigration', url: 'https://www.e-arrivalcard.go.kr/',
      keywords: ['입국신고', '전자입국신고', '入国申告', 'arrival card', 'arrival declaration'],
      ko: ['전자입국신고', '출발 전에 본인이 신고 대상인지 확인하세요.', '공식 전자입국신고서 사이트에서 신고 대상과 면제 조건을 확인하세요. 신고가 필요한 경우 공식 안내에서 제출 가능 시점과 입력 항목을 보고, 한국 내 숙소 주소와 연락처를 준비하세요.'],
      ja: ['電子入国申告', '出発前に申告が必要か確認しましょう。', '公式の電子入国申告サイトで対象者と免除条件を確認してください。申告が必要な場合は、提出時期と入力項目を確認し、韓国の滞在先の住所と連絡先を用意します。'],
      en: ['Electronic arrival card', 'Find out before departure whether you need to file.', 'Check who must file and who is exempt on the official e-Arrival Card site. If you need to file, check the submission window and required details, and have your address and contact information in Korea ready.'],
    },
    {
      id: 'insurance', chapter: 'before', group: 'support', source: 'study', url: 'https://www.studyinkorea.go.kr/en/life/livingAndHousing.do',
      keywords: ['보험', '건강보험', '의료', '保険', '医療', 'insurance', 'medical coverage', 'nhis'],
      ko: ['의료비와 건강보험', '도착 직후부터 보험이 적용되는지 미리 확인하세요.', '국민건강보험의 가입 시점은 체류자격과 등록 상태에 따라 달라질 수 있어요. Study in Korea에서 본인에게 해당하는 시점을 확인하고, 그 전 기간에 별도 보장이 필요한지 학교와 보험사에 문의하세요.'],
      ja: ['医療費と健康保険', '到着直後から保険が使えるか事前に確認しましょう。', '国民健康保険の加入時期は在留資格や登録状況によって異なります。Study in Korea で加入時期を確認し、それまで別の補償が必要か大学や保険会社に相談してください。'],
      en: ['Health insurance', 'Check when your coverage begins in Korea.', 'National Health Insurance enrollment can depend on your residence status and registration. Check the expected start date on Study in Korea, then ask your university or insurer about coverage before that date.'],
    },
    {
      id: 'registration', chapter: 'campus', group: 'support', source: 'study', url: 'https://www.studyinkorea.go.kr/ko/life/residenceAndStayInfo.do',
      keywords: ['외국인등록', '체류', '外国人登録', '在留', 'foreigner registration', 'residence card', 'immigration'],
      ko: ['외국인등록과 체류', '입국 후 내 체류자격에 필요한 등록을 확인하세요.', '공식 체류 안내에서 등록 대상, 신청 기한과 필요 서류를 먼저 확인하세요. 학교에서 안내하는 단체 신청이나 서류 발급 일정이 있는지 국제교류처 공지에서 확인해 두면 준비하기 수월해요.'],
      ja: ['外国人登録と在留', '入国したら、自分の在留資格に必要な登録を確認しましょう。', '公式の在留案内で登録対象、申請期限、必要書類を確認してください。大学の一括申請や書類発行の日程があるか、国際交流処のお知らせも確認しましょう。'],
      en: ['Foreigner registration and residence', 'Check which registration steps your status requires after arrival.', 'Use the official residence guide to confirm whether you must register, the deadline, and the documents to prepare. Check university notices for group appointments or when the university can issue any required documents.'],
    },
    {
      id: 'visa', chapter: 'before', group: 'support', source: 'study', url: 'https://www.studyinkorea.go.kr/ko/plan/visaAndStay.do',
      keywords: ['비자', '유학비자', '체류자격', '사증', '입국', '출입국', 'ビザ', '留学査証', '在留資格', 'visa', 'visas', 'immigration', 'study visa'],
      ko: ['유학 비자', '출국 전에 어디서 준비를 시작하나요?', '입학허가서를 받은 뒤 과정에 맞는 비자 종류와 준비 서류를 확인하세요. 신청할 나라의 한국 대사관 또는 영사관 안내에서 예약, 서류, 심사 일정을 확인하고 계획에 반영하세요.'],
      ja: ['留学ビザ', '出発前にまず何を確認しますか？', '入学許可を受け取ったら、留学課程に合うビザの種類と必要書類を確認します。申請先の韓国大使館・領事館の案内で、予約、書類、審査日程を確認してください。'],
      en: ['Student visa', 'Where do I start before leaving for Korea?', 'Once you receive your admission letter, check which visa and documents apply to your program. Confirm appointments, documents, and processing times with the Korean embassy or consulate where you will apply.'],
    },
    {
      id: 'rent', chapter: 'before', group: 'life', source: 'busan', url: 'https://www.busan.go.kr/eng/bshouse04',
      keywords: ['집 구하기', '집구하기', '자취', '월세', '전세', '보증금', '임대차', '원룸', '賃貸', '家探し', '家賃', '敷金', 'rent', 'apartment', 'lease', 'deposit', 'off campus'],
      ko: ['교외 주거와 임대차', '월세와 전세를 비교할 때 무엇을 보나요?', '계약 전에 월 납부액, 보증금, 계약 기간과 집주인 정보를 문서에서 확인하세요. 부산시 주거 안내의 전세·월세 설명과 서명 전 확인 항목을 체크리스트로 활용할 수 있어요.'],
      ja: ['学外の住まいと賃貸', 'ウォルセとチョンセは何を見て比べますか？', '署名する前に、毎月の支払額、保証金、契約期間、貸主の情報を書面で確認します。釜山市の住宅案内には契約前に確認すべき項目が掲載されています。'],
      en: ['Off-campus housing', 'What should I compare before signing a lease?', 'Check the rent, deposit, lease term, and landlord details in writing. Use Busan’s guide to compare monthly rent (wolse) and lump-sum deposit leases (jeonse), and review its pre-signing checklist.'],
    },
    {
      id: 'guarantor', chapter: 'before', group: 'life', source: 'busan', url: 'https://www.busan.go.kr/eng/study-busan-hub',
      keywords: ['보증인', '연대 보증', '보증기관', '保証人', '連帯保証', 'guarantor', 'cosigner', 'co signer', 'guarantors'],
      ko: ['보증인을 요구받았을 때', '계약서에 보증인이 필요하다고 하면 어떡하나요?', '중개사나 임대인에게 개인 보증인을 뜻하는지, 다른 방식이 가능한지, 누가 어떤 책임을 지는지 서면으로 물어보세요. 설명을 이해하기 어렵다면 서명 전에 부산시 Study Busan Hub의 주거·부동산 상담을 확인하세요.'],
      ja: ['保証人を求められたとき', '契約書に保証人が必要と書かれていたら？', '個人の保証人が必要なのか、別の方法はあるか、誰がどの責任を負うのかを書面で確認してください。内容がわかりにくいときは、署名前に Study Busan Hub の不動産相談を確認できます。'],
      en: ['When asked for a guarantor', 'What should I ask if the lease requires a guarantor?', 'Ask in writing whether the agent or landlord means a personal guarantor, what alternatives they accept, and who would be responsible for what. If the terms are unclear, check Study Busan Hub’s real-estate counseling before signing.'],
    },
    {
      id: 'timetable', chapter: 'campus', group: 'support', source: 'bufs', url: 'https://oiaglobal.bufs.ac.kr/it',
      keywords: ['시간표', '수강', '수강신청', '포털', '출결', '이클래스', '時間割', '履修', '出席', 'じかんわり', 'timetable', 'attendance', 'e class', 'class schedule', 'course registration', 'portal'],
      ko: ['시간표와 첫 수업', '수강신청 후 강의실과 시간을 어디서 보나요?', '학생포털에서 수업 → 개인시간표로 들어가세요. 온라인 수업과 과제는 E-Class에서, 전자출결 앱 사용법은 국제교류처 IT 안내에서 확인할 수 있어요.'],
      ja: ['時間割と最初の授業', '履修登録後、教室と時間はどこで確認しますか？', '学生ポータルの「수업（授業）」→「개인시간표（個人時間割）」を開きます。オンライン授業と課題は E-Class、電子出席の使い方は国際交流処の IT 案内で確認してください。'],
      en: ['Timetable and first classes', 'Where do I find my class times and rooms?', 'After registering, open Student Portal → Classes → Personal Timetable. Use E-Class for online lessons and assignments, and check the Office of International Affairs IT guide for electronic attendance.'],
    },
    {
      id: 'library', chapter: 'campus', group: 'support', source: 'bufs', url: 'https://library.bufs.ac.kr/',
      keywords: ['도서관', '중앙도서관', '대출', '열람실', '좌석', '스터디룸', '図書館', '貸出', '閲覧席', 'library', 'borrow', 'study room', 'reading room', 'seat'],
      ko: ['중앙도서관 이용', '책을 빌리고 공부할 자리는 어떻게 구하나요?', '모바일 학생증으로 들어가 책을 빌리고, 도서관 앱에서 열람 좌석과 스터디룸을 예약해요. 이용시간과 방학 중 변경은 도서관 공지에서 확인하세요.'],
      ja: ['中央図書館の使い方', '本を借りたり、勉強する席を確保したりするには？', 'モバイル学生証で入館して本を借り、図書館アプリで閲覧席やスタディルームを予約します。利用時間や休暇中の変更は図書館のお知らせで確認してください。'],
      en: ['Using the Central Library', 'How do I borrow books and find a place to study?', 'Enter with your mobile student ID, borrow books, and book reading seats or study rooms in the library app. Check library notices for hours and vacation changes.'],
    },
    {
      id: 'embassy', chapter: 'campus', group: 'support', source: 'mofa', url: 'https://www.mofa.go.kr/www/pgm/m_4073/uss/cnsrshp/inKoEmblgbdAdres.do',
      keywords: ['대사관', '영사관', '여권', '주한공관', '大使館', '領事館', 'パスポート', 'embassy', 'embassies', 'consulate', 'passport'],
      ko: ['나라별 대사관·영사관', '한국에서 내 나라 공관을 어떻게 찾나요?', '외교부 주한공관주소록에서 국가명을 찾아 주소와 연락처를 확인하세요. 여권 재발급이나 분실 신고에 필요한 절차와 방문 예약은 해당 공관에 직접 문의하세요.'],
      ja: ['国別の大使館・領事館', '韓国にある自分の国の公館はどう探しますか？', '韓国外務省の在韓公館名簿で国名を探し、住所と連絡先を確認してください。パスポートの再発行や紛失時の手続き、来館予約は各公館に直接問い合わせましょう。'],
      en: ['Embassies and consulates by country', 'How do I find my country’s mission in Korea?', 'Look up your country in the Korean foreign ministry directory for addresses and contact details. Ask your mission directly about lost passports, replacements, and appointment requirements.'],
    },
    {
      id: 'funding', chapter: 'campus', group: 'support', source: 'bufs', url: 'https://oiaglobal.bufs.ac.kr/undergraduate',
      keywords: ['장학금', '장학', '지원금', '등록금 감면', '재정 지원', '奨学金', '学費支援', '授業料減免', 'しょうがくきん', 'scholarship', 'scholarships', 'funding', 'financial aid', 'tuition waiver', 'grant'],
      ko: ['장학금과 생활 지원', '입학과 재학 중 장학금은 어디서 확인하나요?', '학부 입학 안내에서 외국인 입학 장학을 확인하세요. 재학생 장학과 생활 지원은 국제교류처 공지에서 현재 학기 대상과 신청 여부를 확인하고, 조건이 모호하면 국제학생지원팀에 문의하세요.'],
      ja: ['奨学金と生活支援', '入学時と在学中の奨学金はどこで確認しますか？', '学部入試案内で外国人向けの入学奨学金を確認できます。在学生向けの奨学金や生活支援は、国際交流処の当該学期のお知らせで対象と申請方法を確認してください。'],
      en: ['Scholarships and financial support', 'Where can I find admission and continuing-student funding?', 'The undergraduate page lists admission scholarships for international applicants. For continuing-student awards or living support, look at the Office of International Affairs notices for your current semester and confirm the eligibility rules with the student support team.'],
    },
    {
      id: 'outing', chapter: 'life', group: 'life', source: 'district', url: 'https://www.geumjeong.go.kr/index.geumj?menuCd=DOM_000000413009000000',
      keywords: ['나들이', '산책', '놀러', '회동수원지', '회동저수지', '땅뫼산', '관광', '散歩', '観光', 'お出かけ', 'outing', 'walk', 'walking', 'hike', 'reservoir', 'day trip'],
      ko: ['금정구 나들이', '금정구에서 한적하게 걸을 만한 곳은 어디인가요?', '회동수원지 주변의 땅뫼산 황토숲길은 숲과 물가를 함께 볼 수 있는 산책 코스예요. 출발하기 전에 부산 공식 관광 안내에서 진입 위치와 이동 방법을 확인하세요.'],
      ja: ['金井区へお出かけ', '金井区でゆっくり散歩できる場所は？', '回東水源池の周りにあるタンメ山の黄土の森の道は、森と水辺を眺めながら歩ける散策コースです。出かける前に釜山の公式観光案内で入口と行き方を確認しましょう。'],
      en: ['A day out in Geumjeong', 'Where can I take a quiet walk in Geumjeong?', 'The Ttangmoesan forest trail beside Hoedong Reservoir takes you through woodland and along the water. Check Visit Busan for the trail entrance and directions before leaving.'],
    },
    {
      id: 'work', chapter: 'life', group: 'life', source: 'study', url: 'https://www.studyinkorea.go.kr/ko/life/residenceAndStayInfo.do',
      keywords: ['알바', '아르바이트', '시간제취업', '시간제 취업', '구인', '취업 허가', 'アルバイト', 'バイト', '資格外活動', 'part time', 'parttime', 'work permit', 'student job', 'job'],
      ko: ['유학생 아르바이트', '알바 자리를 알아보기 전에 뭘 해야 하나요?', '먼저 국제학생지원팀에 내 체류자격으로 가능한 일과 필요한 확인 서류를 물어보세요. 학교의 유학생 공지에서 채용 정보를 확인하고, 필요한 시간제취업 허가를 받은 후 근무를 시작하세요.'],
      ja: ['留学生のアルバイト', 'アルバイトを探す前に何を確認しますか？', 'まず、在留資格で認められる仕事と必要な確認書類を大学の留学生担当窓口に聞きましょう。大学の求人情報を確認し、必要な時間制就業の許可を得てから働き始めてください。'],
      en: ['Part-time work for students', 'What should I check before looking for a job?', 'Ask your university’s international student team which jobs your status allows and which documents you need. Look for openings in the university’s international student notices, and obtain the required part-time work authorization before starting work.'],
    },
    {
      id: 'admission', chapter: 'before', group: 'support', source: 'bufs', url: 'https://oiaglobal.bufs.ac.kr/undergraduate',
      keywords: ['입학', '입시', '원서', '모집요강', '제출서류', '서류', '신입학', '편입', '입학지원', '입학 신청', '出願', '入試', '入学', 'しゅつがん', 'にゅうがく', 'admission', 'admissions', 'apply', 'application', 'applications', 'enrollment', 'transcript'],
      ko: ['외국인 학부 입학', '지원 준비는 무엇부터 하나요?', '지원할 학기의 모집요강에서 자격과 제출 서류부터 확인하세요. 대학 안내에 따르면 온라인 접수와 전형료 납부 후 원본 서류를 우편이나 방문으로 제출합니다. 이후 서류 심사와 면접이 진행되며, 접수 날짜와 전형료는 해당 학기 모집요강에서 확인할 수 있어요.'],
      ja: ['外国人向け学部入試', '出願は何から始めればいいですか？', 'まず、出願する学期の募集要項で出願資格と提出書類を確認してください。大学の案内では、オンライン出願と選考料の支払いの後、原本を郵送または窓口への持参で提出します。その後、書類審査と面接があります。受付期間や選考料は該当学期の募集要項で確認してください。'],
      en: ['Undergraduate admissions', 'Where should international applicants start?', 'Start with the application guide for your intended semester and check eligibility and required documents. BUFS lists an online application, fee payment, and submission of original documents by mail or in person, followed by screening and an interview. The semester’s guide gives application dates and fees.'],
    },
    {
      id: 'events', chapter: 'campus', group: 'support', source: 'bufs', url: 'https://oiaglobal.bufs.ac.kr/photo_gallery',
      keywords: ['학교 행사', '교내 행사', '문화 교류', '문화체험', '여름학교', '교류 활동', '学内行事', '大学行事', '文化交流', 'サマースクール', 'campus event', 'campus events', 'cultural exchange', 'summer school'],
      ko: ['교내 행사와 교류', '유학생은 어떤 활동에 참여했나요?', '경주 문화 체험에서는 유학생과 한국인 학생이 함께 한복을 입고 유적지를 둘러봤어요. 공식 사진 갤러리에는 이런 활동의 기록이 올라옵니다. 참가할 활동을 찾으려면 이 페이지에서 ‘유학생 공지’를 검색해 보세요.'],
      ja: ['学内行事と交流', '留学生はどんな活動に参加していますか？', '慶州での文化体験では、留学生と韓国の学生が一緒に韓服を着て遺跡を巡りました。公式フォトギャラリーではこのような活動の記録を見られます。募集中の活動を探すには、「お知らせ」で検索してください。'],
      en: ['Campus events and exchanges', 'What activities have international students joined?', 'During a cultural trip to Gyeongju, international and Korean students tried on hanbok and visited historic sites together. The official gallery records past activities like this one. Search “student notices” here for activities you can apply for.'],
    },
    {
      id: 'notices', chapter: 'campus', group: 'support', source: 'bufs', url: 'https://oiaglobal.bufs.ac.kr/notice?sca=Incoming',
      keywords: ['유학생 공지', '공지', '국제학생회', '학사', '교환학생', '프로그램 신청', '留学生向け', 'お知らせ', '交換留学', 'notice', 'notices', 'announcements', 'student council', 'exchange program', 'sign up'],
      ko: ['유학생 공지와 모집', '모집 중인 프로그램은 어디서 찾나요?', '국제교류처 공지에서 유학생 대상 프로그램과 학교생활 안내를 확인할 수 있어요. 관심 있는 공지를 열고 신청 대상, 접수 기한, 제출 방법을 확인하세요.'],
      ja: ['留学生向けのお知らせ', '募集中のプログラムはどこで探せますか？', '国際交流処のお知らせで、留学生向けのプログラムや学生生活の案内を確認できます。気になる記事を開き、対象者、締め切り、申し込み方法を確認してください。'],
      en: ['International student notices', 'Where can I find programs accepting applications?', 'The Office of International Affairs posts programs and campus announcements for international students. Open the relevant notice and check eligibility, the deadline, and how to apply.'],
    },
    {
      id: 'housing', chapter: 'before', group: 'life', source: 'bufs', url: 'https://oiaglobal.bufs.ac.kr/oncampus',
      keywords: ['기숙사', '생활관', '숙소', '기숙사비', '이불', '베개', '침구', '学生寮', '寮', '寮費', '入寮', 'りょう', 'りょうひ', '寝具', 'dorm', 'dorms', 'dormitory', 'housing', 'accommodation', 'bedding', 'pillow'],
      ko: ['교내 기숙사', '기숙사에 들어갈 때 무엇을 챙기나요?', '국제교류처 안내에 따르면 기숙사에는 침대와 책상, 책장, 옷장이 갖춰져 있지만 이불과 베개는 직접 준비해야 해요. 신청 기간과 비용은 공식 안내에 연결된 기숙사 홈페이지에서 해당 학기 공지를 확인하세요.'],
      ja: ['大学の学生寮', '入寮時に何を持っていけばいいですか？', '国際交流処によると、学生寮にはベッド、机、本棚、クローゼットがありますが、掛け布団と枕は各自で用意します。申し込み期間と寮費は、公式案内から寮のウェブサイトに進み、該当学期のお知らせを確認してください。'],
      en: ['Campus housing', 'What should I bring to the dorm?', 'The Office of International Affairs lists a bed, desk, bookshelf, and wardrobe, but says to bring your own blanket and pillow. For application dates and fees, follow the link to the dorm website and check the notice for your semester.'],
    },
    {
      id: 'food', chapter: 'life', group: 'life', source: 'district', url: 'https://www.geumjeong.go.kr/tour/index.geumj?menuCd=DOM_000000414004002014',
      keywords: ['맛집', '먹거리', '밥집', '식당', '음식점', '범어사역', '부산대', 'グルメ', '飲食店', 'レストラン', 'ランチ', 'food', 'dining', 'restaurant', 'restaurants', 'eat', 'cafes'],
      ko: ['금정구 먹거리', '어느 동네에 가면 식당을 찾기 편한가요?', '범어사역 근처나 부산대 앞에서 먹거리 골목을 찾아보세요. 금정산성 먹거리촌이 있는 금성동에서는 오리고기와 도토리묵 등을 맛볼 수 있어요. 구청 안내에서 골목 위치를 확인하고, 영업시간은 가게별로 확인하세요.'],
      ja: ['金井区のグルメ', '飲食店を探しやすいエリアはどこですか？', '梵魚寺駅周辺や釜山大学前に飲食店が集まっています。金井山城のグルメ街がある金城洞では、鴨料理やどんぐりの寒天寄せなどが名物です。エリアの場所は区の案内で、営業時間はお店ごとに確認してください。'],
      en: ['Dining in Geumjeong', 'Which areas are good for finding places to eat?', 'Try the dining streets around Beomeosa Station or Pusan National University. Geumseong-dong, home to the Geumjeongsanseong food village, is known for dishes such as duck and acorn jelly. The district guide lists locations; check opening hours with individual businesses.'],
    },
    {
      id: 'festival', chapter: 'life', group: 'life', source: 'district', url: 'https://www.geumjeong.go.kr/festival/index.geumj?menuCd=DOM_000001103001000000',
      keywords: ['축제', '금정산성', '지역 행사', '祭り', 'まつり', '金井山城', 'festival', 'festivals', 'geumjeongsanseong'],
      ko: ['금정산성축제', '다음 축제 일정은 어디서 확인하나요?', '금정구청 축제 공지에서 방문하려는 연도의 게시물을 확인하세요. 공지 제목을 눌러 본문과 첨부파일에서 날짜, 장소와 참가 방법을 확인할 수 있어요. 지난 행사 공지는 다음 행사 일정과 구분해 주세요.'],
      ja: ['金井山城祭り', '次回の開催日はどこで確認できますか？', '金井区庁の祭りのお知らせで、行きたい年の記事を探してください。記事の本文や添付ファイルに日程、会場、参加方法が掲載されます。過去の開催情報と次回の予定を区別して確認してください。'],
      en: ['Geumjeongsanseong Festival', 'Where can I check the next festival’s dates?', 'Look for posts for the year you plan to visit on the district’s festival notice board. Open the notice and any attachments for dates, venues, and participation details. Older posts may cover past events.'],
    },
  ],
  libraryDetails: {
    admission: {
      ko: [
        ['지원 절차 8단계', '국제교류처 학부 입학 안내의 순서는 온라인 지원 → 전형료 납부 → 서류 원본 제출(우편·방문) → 서류 심사 → Zoom 면접 → 합격자 발표 → 등록금 납부 → 표준입학허가서 발급이에요.'],
        ['지난 모집 일정 예시', '2026학년도 2학기(가을) 외국인 신·편입학 모집은 1차 2026년 4월 1일~15일, 2차 5월 18일~29일(각 17:00까지) 원서를 받았어요. 다음 학기 일정은 새 모집 공지에서 확인하세요.'],
        ['외국인 전용 과정', '글로벌인재융합전공에는 한국어문화교육 트랙과 글로벌경영 트랙이 있어요. 학교는 이 밖에 5개 대학 42개 전공을 함께 안내해요.'],
        ['제출 서류 확인', '모집 공지에는 국문·영문·베트남어·중국어 모집요강과 제출서류 체크리스트 PDF가 붙어 있고, 제출 서류는 여기에 정리돼 있어요. 원본 제출 마감도 같은 문서에서 확인하세요.'],
      ],
      ja: [
        ['出願の8ステップ', '国際交流処の学部入試案内では、オンライン出願 → 選考料の支払い → 書類原本の提出（郵送・持参）→ 書類審査 → Zoom面接 → 合格発表 → 授業料の納付 → 標準入学許可書の発行、の順です。'],
        ['過去の募集日程の例', '2026年度後期（秋）の外国人新入学・編入学の募集は、1次が2026年4月1日〜15日、2次が5月18日〜29日（いずれも17:00まで）でした。次の学期の日程は新しい募集のお知らせで確認してください。'],
        ['外国人専用の課程', 'グローバル人材融合専攻には、韓国語文化教育トラックとグローバル経営トラックがあります。このほか5つの単科大学・42専攻も案内されています。'],
        ['提出書類の確認', '募集のお知らせには韓国語・英語・ベトナム語・中国語の募集要項と提出書類チェックリスト（PDF）が添付されており、提出書類はそこにまとめられています。原本の提出期限も同じ資料で確認しましょう。'],
      ],
      en: [
        ['Eight steps to apply', 'The undergraduate admissions page lists: online application → fee payment → original documents by mail or in person → document review → Zoom interview → results → tuition payment → standard admission letter.'],
        ['Example of a past intake', 'For fall 2026 (new and transfer admissions), BUFS accepted applications in two rounds: April 1–15 and May 18–29, 2026, until 17:00 each day. Look for the new admissions notice for the next intake.'],
        ['Programs for international students', 'The Division of International Studies offers a Korean Language and Culture track and a Global Business track. BUFS also lists 42 majors across five colleges.'],
        ['Required documents', 'The admissions notice attaches the application guide (Korean, English, Vietnamese, Chinese) and a document checklist PDF. Check the deadline for original documents in the same files.'],
      ],
      links: [
        { url: 'https://oiaglobal.bufs.ac.kr/notice/345?sca=Admissions', ko: '2026 가을학기 모집 공지(체크리스트 첨부)', ja: '2026年秋学期の募集案内（チェックリスト添付）', en: 'Fall 2026 admissions notice with checklist' },
        { url: 'https://m.bufs.ac.kr/Degree_Default.aspx', ko: '부산외대 온라인 지원', ja: '釜山外大 オンライン出願', en: 'BUFS online application' },
      ],
    },
    visa: {
      ko: [
        ['D-2(학위과정) 기본 서류', 'Study in Korea는 여권 사본, 6개월 이내 사진, 학교 사업자등록증 사본, 표준입학허가서, 최종학력 증명서, 재정능력 입증서류를 안내해요. 결핵진단서와 가족관계 서류는 해당자만 내요.'],
        ['D-4(어학연수) 기본 서류', '어학연수는 표준입학허가서와 함께 재학 또는 최종학력 증명서, 재정능력 입증서류, 학업계획서를 안내해요.'],
        ['표준입학허가서는 언제', '부산외대 절차에서는 등록금을 낸 뒤 표준입학허가서가 발급돼요. 공관 예약은 이 서류를 받을 시점에 맞춰 계획하세요.'],
        ['공관별 추가 서류', 'Study in Korea는 비자를 신청하는 나라의 한국 공관장(대사관·총영사관 등)에게 신청한다고 안내해요. 국가와 과정에 따라 서류가 더 필요할 수 있어요. 수수료와 심사 기간도 신청할 공관 안내가 기준이에요.'],
      ],
      ja: [
        ['D-2（学位課程）の基本書類', 'Study in Koreaでは、パスポートの写し、6か月以内の写真、大学の事業者登録証の写し、標準入学許可書、最終学歴証明書、財政能力の証明書類が案内されています。結核診断書と家族関係書類は該当者のみです。'],
        ['D-4（語学研修）の基本書類', '語学研修では、標準入学許可書に加えて在学または最終学歴の証明書、財政能力の証明書類、学業計画書が案内されています。'],
        ['標準入学許可書の時期', '釜山外大の手続きでは、授業料の納付後に標準入学許可書が発行されます。公館の予約はこの書類が届く時期に合わせましょう。'],
        ['公館ごとの追加書類', 'Study in Koreaでは、申請する国の韓国公館（大使館・総領事館など）の長に申請すると案内されています。国や課程によって追加書類が必要な場合があります。手数料と審査期間も申請先の公館の案内に従ってください。'],
      ],
      en: [
        ['Basic D-2 (degree) documents', 'Study in Korea lists a passport copy, a photo taken within six months, the university’s business registration copy, the standard admission letter, your final education certificate, and proof of funds. A TB certificate and family documents apply only in some cases.'],
        ['Basic D-4 (language) documents', 'For language training, it lists the standard admission letter, an enrollment or final education certificate, proof of funds, and a study plan.'],
        ['When the admission letter arrives', 'At BUFS, the standard admission letter is issued after tuition payment. Plan your consulate appointment around that date.'],
        ['Extra documents by mission', 'Study in Korea says to apply to the head of the Korean overseas mission in your country (embassy, consulate general, and so on). Your country or program may need more documents. Fees and processing times follow the mission where you apply.'],
      ],
      links: [
        { url: 'https://www.visa.go.kr/', ko: '대한민국 비자포털', ja: '韓国ビザポータル', en: 'Korea Visa Portal' },
      ],
    },
    housing: {
      ko: [
        ['방과 시설', '교내 기숙사 1관은 1,316명(남 454명, 여 862명)이 지내는 2인실이에요. 침대, 책상, 책장, 옷장이 있고 이불과 베개는 직접 준비해요.'],
        ['비용 예시', '국제교류처 안내 기준으로 학기+방학(약 5.5개월) 1,433,000원, 학기(약 3.5개월) 997,000원이에요. 이 금액에는 돌려받는 보증금 100,000원이 들어 있어요.'],
        ['식권', '기숙사생은 학기 중 식권을 사야 해요. A형 116식 394,400원, B형 174식 556,800원, C형 232식 696,000원으로 안내돼 있어요.'],
        ['신청과 합격 발표', '신청 기간과 합격 발표는 기숙사 홈페이지와 국제교류처 공지에 올라와요. 금액은 학기마다 바뀔 수 있으니 신청 전에 다시 확인하세요.'],
      ],
      ja: [
        ['部屋と設備', '学内の第1寮は1,316人（男性454人、女性862人）が暮らす2人部屋です。ベッド、机、本棚、クローゼットがあり、布団と枕は自分で用意します。'],
        ['費用の例', '国際交流処の案内では、学期＋休暇（約5.5か月）が1,433,000ウォン、学期のみ（約3.5か月）が997,000ウォンです。返金される保証金100,000ウォンを含みます。'],
        ['食券', '寮生は学期中の食券購入が必要です。Aプラン116食394,400ウォン、Bプラン174食556,800ウォン、Cプラン232食696,000ウォンと案内されています。'],
        ['申し込みと合格発表', '申込期間と合格発表は寮のホームページと国際交流処のお知らせに掲載されます。金額は学期によって変わることがあるため、申し込み前に確認してください。'],
      ],
      en: [
        ['Rooms and furniture', 'On-campus Dormitory 1 houses 1,316 students (454 male, 862 female) in double rooms. Each has a bed, desk, bookshelf, and closet. Bring your own blanket and pillow.'],
        ['Example costs', 'The Office of International Affairs lists KRW 1,433,000 for a semester plus vacation (about 5.5 months) and KRW 997,000 for a semester (about 3.5 months), including a refundable KRW 100,000 deposit.'],
        ['Meal vouchers', 'Dormitory residents must buy semester meal vouchers: Plan A, 116 meals for KRW 394,400; Plan B, 174 for KRW 556,800; Plan C, 232 for KRW 696,000.'],
        ['Applying and results', 'Application periods and results appear on the dormitory site and in international office notices. Prices can change by semester, so check again before applying.'],
      ],
      links: [
        { url: 'https://dorm.bufs.ac.kr/', ko: '부산외대 기숙사 홈페이지', ja: '釜山外大 寮ホームページ', en: 'BUFS dormitory website' },
      ],
    },
    rent: {
      ko: [
        ['전세와 월세', '부산시 안내에 따르면 전세는 큰 보증금을 맡기고 월세 없이 보통 2년 사는 방식이에요. 월세는 보증금이 적거나 없고 매달 임대료를 내요.'],
        ['계약할 때 볼 것', '계약 기간과 연장 조건, 납부 방법과 연체했을 때의 결과, 집 사용 제한을 확인하세요. 등기부등본으로 집의 등기 상태와 집주인의 큰 빚도 확인하라고 안내해요.'],
        ['집 찾기', 'Study in Korea는 다방, 직방, 네이버부동산 같은 앱을 소개하고 계약 전 직접 방문을 권해요. 부산시는 공인중개사를 통하는 편이 더 안전하다고 안내해요.'],
        ['문의처', '부산시 안내는 계약 문제가 있을 때 한국공인중개사협회 부산지부(051-803-8060~2, 부산진구 동성로 144 적십자빌딩 9층)에 연락하라고 해요.'],
      ],
      ja: [
        ['チョンセとウォルセ', '釜山市の案内では、チョンセは高額の保証金を預けて家賃なしで通常2年住む方式です。ウォルセは保証金が少ないかなく、毎月家賃を払います。'],
        ['契約時の確認事項', '契約期間と延長条件、支払い方法と延滞時の扱い、住まいの使用制限を確認します。登記簿謄本で建物の登記状況と貸主の大きな債務を確かめるよう案内されています。'],
        ['家の探し方', 'Study in Koreaは、ダバン、ジクバン、NAVER不動産などのアプリを紹介し、契約前の内見を勧めています。釜山市は不動産仲介業者を通すほうが安全だとしています。'],
        ['相談先', '釜山市の案内では、契約でトラブルがあれば韓国公認仲介士協会釜山支部（051-803-8060〜2、釜山鎮区東城路144 赤十字ビル9階）に連絡するよう案内されています。'],
      ],
      en: [
        ['Jeonse and wolse', 'Busan’s guide describes jeonse as a large deposit with no monthly rent, usually for two years. Wolse means a small or no deposit plus monthly rent.'],
        ['Check when signing', 'Look at the lease term and renewal, payment method and late-payment terms, and any restrictions on use. The city also advises checking the property registry (deunggibu deungbon) for ownership and serious debts.'],
        ['Finding a place', 'Study in Korea mentions apps such as Dabang, Zigbang, and Naver Land and recommends visiting in person. Busan notes it is safer to work through a licensed agent.'],
        ['Where to ask', 'For contract problems, Busan’s guide points to the Korea Association of Realtors, Busan branch: 051-803-8060 to 8062 (9F Red Cross Building, 144 Dongseong-ro, Busanjin-gu).'],
      ],
      links: [
        { url: 'https://www.studyinkorea.go.kr/en/life/livingAndHousing.do', ko: 'Study in Korea 주거 안내', ja: 'Study in Korea 住まいの案内', en: 'Study in Korea housing guide' },
      ],
    },
    guarantor: {
      ko: [
        ['보증인이 필요할 수 있어요', '부산시 주거 안내는 보증인을 임차인의 의무를 책임지는 사람으로 설명하고, 안정적인 직업과 소득이 있는 가까운 사람을 권하며 학교나 회사가 맡는 경우도 있다고 해요. 누가, 얼마까지, 언제까지 책임지는지 계약서 문구로 확인하세요.'],
        ['Study Busan Hub 상담', '부산 유학생 지원센터인 Study Busan Hub는 부동산 등 전문 상담을 예약제로 하고, 전세사기 예방 교육도 안내해요.'],
        ['연락 방법', '전화 1600-0051(2번), 평일 09:00~18:00. 부산 연제구 중앙대로 1000 2층, 1호선 시청역 2번 출구에서 걸어서 5분이에요.'],
        ['상담 언어', '공식 페이지에 적힌 상담 언어는 한국어, 영어, 중국어, 베트남어, 러시아어, 우크라이나어예요.'],
      ],
      ja: [
        ['保証人が必要な場合', '釜山市の住宅案内は、保証人を借り手の義務に責任を負う人と説明し、安定した仕事と収入のある身近な人を挙げ、学校や会社が担う場合もあるとしています。誰が、いくらまで、いつまで責任を負うのかを契約書の文言で確認してください。'],
        ['Study Busan Hubの相談', '釜山の留学生支援センター「Study Busan Hub」は、不動産などの専門相談を予約制で行い、チョンセ詐欺の予防教育も案内しています。'],
        ['連絡方法', '電話1600-0051（2番）、平日09:00〜18:00。釜山市蓮堤区中央大路1000 2階、1号線市庁駅2番出口から徒歩5分です。'],
        ['相談言語', '公式ページに記載された相談言語は、韓国語、英語、中国語、ベトナム語、ロシア語、ウクライナ語です。'],
      ],
      en: [
        ['A guarantor may be requested', 'Busan’s housing guide describes a guarantor as someone who takes responsibility for the tenant’s obligations, suggests a close contact with stable work and income, and notes that a school or company may sometimes serve. Check in the lease who is responsible, for how much, and for how long.'],
        ['Study Busan Hub counseling', 'Study Busan Hub, the city’s international student support center, offers specialist counseling, including real estate, by appointment, plus jeonse fraud prevention sessions.'],
        ['How to reach it', 'Call 1600-0051 (press 2), weekdays 09:00–18:00. It is on the 2nd floor of 1000 Jungang-daero, Yeonje-gu, a 5-minute walk from Exit 2 of City Hall Station on Line 1.'],
        ['Counseling languages', 'The official page lists Korean, English, Chinese, Vietnamese, Russian, and Ukrainian.'],
      ],
      links: [
        { url: 'https://www.busan.go.kr/eng/bshouse04', ko: '부산시 전세·월세 계약 안내', ja: '釜山市 チョンセ・ウォルセ契約案内', en: 'Busan jeonse and wolse guide' },
        { url: 'https://www.busan.go.kr/eng/study-busan-hub', ko: 'Study Busan Hub 안내', ja: 'Study Busan Hub の案内', en: 'Study Busan Hub' },
      ],
    },
    packing: {
      ko: [
        ['입국 심사 순서', 'Study in Korea 안내에 따르면 외국인 심사대에 줄을 선 뒤 여권을 내고, 17세 이상은 지문과 얼굴 사진을 등록해요.'],
        ['세관 신고', '신고할 물품이 있다면 온라인으로 세관 신고를 하고 받은 QR 코드로 자동 게이트를 지나는 방법이 안내돼 있어요.'],
        ['공항에서 이동', '공항 택시는 정식 택시 승강장을 이용하세요. Study in Korea는 불법 콜밴을 주의하라고 안내해요.'],
        ['도착 후 바로 필요한 것', 'Study in Korea 생활 안내에는 휴대전화 개통에 외국인등록증(후불), 여권(선불), 학생증이 나와 있고, 은행 계좌에는 신분증(여권 또는 외국인등록증), 서명이나 도장, 금융거래 목적 증빙서류가 나와 있어요. 통신사 외국어 상담은 SKT 080-011-6000, KT 02-2190-1180, LG U+ 1544-0010이에요.'],
      ],
      ja: [
        ['入国審査の流れ', 'Study in Koreaによると、外国人用の審査レーンに並び、パスポートを提示します。17歳以上は指紋と顔写真を登録します。'],
        ['税関申告', '申告する物がある場合は、オンラインで税関申告をし、受け取ったQRコードで自動ゲートを通る方法が案内されています。'],
        ['空港からの移動', 'タクシーは正規の乗り場を使いましょう。Study in Koreaは違法なコールバンに注意するよう案内しています。'],
        ['到着後すぐ必要なもの', 'Study in Koreaの生活案内では、携帯電話の契約に外国人登録証（後払い）、パスポート（プリペイド）、学生証が挙げられ、銀行口座には身分証（パスポートか外国人登録証）、署名または印鑑、取引目的の証明書類が挙げられています。通信会社の外国語相談はSKT 080-011-6000、KT 02-2190-1180、LG U+ 1544-0010です。'],
      ],
      en: [
        ['Immigration steps', 'Study in Korea says to queue at the foreigners’ line and show your passport. Travelers aged 17 and over give fingerprints and a face photo.'],
        ['Customs', 'If you have goods to declare, you can declare online and pass the automated gate with the QR code you receive.'],
        ['Leaving the airport', 'Use the official taxi stands. Study in Korea warns against illegal “call vans.”'],
        ['First things in Korea', 'Study in Korea’s living guide lists a residence card (postpaid), passport (prepaid), and student ID for a phone plan, and one photo ID (passport or residence card), a signature or seal, and proof of purpose for a bank account. Carrier help lines in foreign languages: SKT 080-011-6000, KT 02-2190-1180, LG U+ 1544-0010.'],
      ],
      links: [
        { url: 'https://www.studyinkorea.go.kr/ko/life/immigration.do', ko: 'Study in Korea 입국 안내', ja: 'Study in Korea 入国案内', en: 'Study in Korea arrival guide' },
        { url: 'https://www.studyinkorea.go.kr/en/life/livingAndHousing.do', ko: 'Study in Korea 생활 안내(휴대전화·은행)', ja: 'Study in Korea 生活案内（携帯電話・銀行）', en: 'Study in Korea living guide (phone and bank)' },
      ],
    },
    'arrival-card': {
      ko: [
        ['언제, 얼마에', '공식 사이트는 대한민국 도착 3일 전부터 수수료 없이 온라인으로 신고할 수 있다고 안내해요.'],
        ['신고 대상', '대한민국 비자를 가진 사람과 K-ETA 면제자 등이 대상이에요. 유학 비자로 들어온다면 대상에 해당하는지 사이트의 내비게이터로 확인하세요.'],
        ['신고하지 않아도 되는 경우', '유효한 외국인등록증 소지자와 K-ETA를 받은 사람 등은 제외돼요. 단, K-ETA가 있어도 비자로 입국하면 신고해야 해요.'],
        ['신고 순서와 주의', '약관 동의(이메일) → 여권 정보 → 여행 정보 → 확인 → 제출 순서예요. 공식 주소는 www.e-arrivalcard.go.kr이고 수수료는 없어요. 하이코리아는 결제 정보를 요구하는 사이트가 공식 서비스가 아니라고 안내해요.'],
      ],
      ja: [
        ['いつ、いくらで', '公式サイトでは、韓国到着の3日前から手数料なしでオンライン申告できると案内しています。'],
        ['申告の対象', '韓国のビザを持つ人やK-ETA免除者などが対象です。留学ビザで入国する場合は、サイトのナビゲーターで対象か確認してください。'],
        ['申告が不要な場合', '有効な外国人登録証を持つ人やK-ETAを取得した人などは対象外です。ただし、K-ETAがあってもビザで入国する場合は申告が必要です。'],
        ['手順と注意', '規約への同意（メール）→ パスポート情報 → 旅行情報 → 確認 → 提出の順です。公式アドレスはwww.e-arrivalcard.go.krで、手数料はかかりません。Hi Koreaは、支払い情報を求めるサイトは公式サービスではないと案内しています。'],
      ],
      en: [
        ['When and how much', 'The official site says you can file online free of charge from three days before arriving in Korea.'],
        ['Who files', 'Korean visa holders and K-ETA-exempt travelers, among others. If you enter on a student visa, use the site’s navigator to confirm.'],
        ['Who does not file', 'Holders of a valid Korean residence card and travelers with an approved K-ETA, among others. If you hold a K-ETA but enter on a visa, you still file.'],
        ['Steps and a warning', 'Agree to the terms (email) → passport details → travel details → review → submit. The official address is www.e-arrivalcard.go.kr and there is no fee. Hi Korea warns that a site asking for payment details is not the official service.'],
      ],
      links: [
        { url: 'https://www.e-arrivalcard.go.kr/portal/guide/eacTargetGuide.do', ko: '전자입국신고 대상자 안내', ja: '電子入国申告の対象者案内', en: 'Who must file the e-Arrival Card' },
      ],
    },
    library: {
      ko: [
        ['출입과 대출', '국제교류처 안내에 따르면 모바일 학생증 QR로 도서관에 들어가고, 학생 1명이 책 10권을 14일 동안 빌릴 수 있어요.'],
        ['열람 좌석', '도서관 앱이나 웹에서 좌석을 배정받아요. 2층 글로컬자료실 241석, 3층 제1주제자료실 370석, 4층 제2주제자료실 186석이 있고 기본 3시간이에요. 배정 후 15분 안에 출입 게이트를 지나야 하고, 끝나기 60분 전부터 1회(3시간) 연장할 수 있어요.'],
        ['스터디룸', '2~4층 스터디룸(총 76석)은 2~8명이 이용 7일 전부터 예약하고 한 번에 3시간 쓸 수 있어요. 예약은 자동 승인되고 스터디룸은 24시간 이용할 수 있다고 안내돼요.'],
        ['이용시간과 전자자료', '도서관 이용시간 페이지는 자료실과 열람실을 24시간 개방으로 안내하지만 관장이 필요에 따라 늘리거나 줄일 수 있어요. 국제교류처 안내에는 자료 이용 시간이 평일 09:00~21:00, 토 09:00~13:00(일·공휴일 휴관)로 따로 적혀 있어 서로 다르니, 방문 전에 도서관 공지(동계방학 이용 안내 포함)를 확인하세요. RISS, DBpia, EBSCO 전자책과 Turnitin, 카피킬러도 이용할 수 있어요.'],
      ],
      ja: [
        ['入館と貸出', '国際交流処の案内では、モバイル学生証のQRコードで入館し、学生1人につき10冊を14日間借りられます。'],
        ['閲覧席', '図書館アプリかウェブで座席を予約します。2階グローカル資料室241席、3階第1主題資料室370席、4階第2主題資料室186席で、基本の利用時間は3時間です。予約後15分以内に入館ゲートを通り、終了60分前から1回（3時間）延長できます。'],
        ['スタディルーム', '2〜4階のスタディルーム（計76席）は2〜8人で、利用日の7日前から予約でき、1回3時間使えます。予約は自動承認で、スタディルームは24時間利用できると案内されています。'],
        ['利用時間と電子資料', '図書館の利用時間ページでは資料室と閲覧室を24時間開放と案内していますが、館長の判断で延長・短縮されることがあります。国際交流処の案内には資料利用の時間が平日09:00〜21:00、土曜09:00〜13:00（日曜・祝日は休館）と別に書かれていて内容が異なるため、来館前に図書館のお知らせ（冬季休暇の利用案内を含む）を確認してください。RISS、DBpia、EBSCOの電子書籍、Turnitin、コピーキラーも使えます。'],
      ],
      en: [
        ['Entry and borrowing', 'The international office says students enter with the mobile student ID QR code and can borrow 10 books for 14 days.'],
        ['Reading seats', 'Book a seat in the library app or website: 241 seats in the 2F Glocal Room, 370 in the 3F First Subject Room, and 186 in the 4F Second Subject Room, for 3 hours. Pass the entry gate within 15 minutes, and extend once, by 3 hours, from 60 minutes before your time ends.'],
        ['Study rooms', 'Study rooms on floors 2–4 (76 seats in all) take 2 to 8 people, can be booked up to 7 days ahead, and are used for 3 hours at a time. Bookings are approved automatically and the rooms are listed as open 24 hours.'],
        ['Hours and e-resources', 'The library hours page lists the stacks and reading rooms as open 24 hours, though the director can extend or shorten hours. The international office page instead lists book access as weekdays 09:00–21:00 and Saturdays 09:00–13:00 (closed Sundays and holidays), so check the library notices, including the winter vacation notice, before you visit. You can also use RISS, DBpia, EBSCO e-books, Turnitin, and CopyKiller.'],
      ],
      links: [
        { url: 'https://library.bufs.ac.kr/library-guide/time', ko: '중앙도서관 이용시간', ja: '中央図書館の利用時間', en: 'Central Library hours' },
        { url: 'https://library.bufs.ac.kr/library-services/seat/guide', ko: '좌석 배정 안내', ja: '座席予約の案内', en: 'Seat booking guide' },
        { url: 'https://library.bufs.ac.kr/library-services/room/guide', ko: '스터디룸 예약 안내', ja: 'スタディルーム予約の案内', en: 'Study room booking guide' },
      ],
    },
    timetable: {
      ko: [
        ['시간표 확인', '수강신청을 마친 뒤 학생포털에 로그인하고 수업 → 개인시간표로 이동하세요.'],
        ['온라인 수업과 과제', 'E-Class에서 강의 영상을 보고 화상 수업에 참여하거나 과제를 제출할 수 있어요.'],
        ['전자출결', '개강 전에 학교 IT 안내에 나온 기기별 설치 방법으로 부산외대 전자출결 앱을 준비하세요. 안드로이드는 Play 스토어에서 “부산외국어대학교 전자출결”을 검색하고, 아이폰은 사파리에서 attend.bufs.ac.kr/app을 열어 설치한다고 안내돼 있어요.'],
      ],
      ja: [
        ['時間割を確認', '履修登録後、学生ポータルにログインし、「수업（授業）」から「개인시간표（個人時間割）」へ進みます。'],
        ['オンライン授業と課題', 'E-Classで講義動画を視聴し、オンライン授業への参加や課題の提出ができます。'],
        ['電子出席', '学期が始まる前に、大学のIT案内にある端末別の手順で釜山外大の電子出席アプリを準備します。AndroidはPlayストアで「부산외국어대학교 전자출결」を検索し、iPhoneはSafariでattend.bufs.ac.kr/appを開いてインストールすると案内されています。'],
      ],
      en: [
        ['Find your timetable', 'After registering for courses, sign in to the Student Portal and open Classes → Personal Timetable.'],
        ['Online classes and assignments', 'Use E-Class to watch recorded lessons, join online classes, and submit assignments.'],
        ['Electronic attendance', 'Before classes begin, follow the university IT guide for your device to set up the BUFS attendance app. On Android, search the Play Store for “부산외국어대학교 전자출결”; on iPhone, open attend.bufs.ac.kr/app in Safari.'],
      ],
      links: [
        { url: 'https://m.bufs.ac.kr/', ko: '부산외대 학생포털', ja: '釜山外大 学生ポータル', en: 'BUFS Student Portal' },
        { url: 'https://eclass.bufs.ac.kr/', ko: '부산외대 E-Class', ja: '釜山外大 E-Class', en: 'BUFS E-Class' },
      ],
    },
    events: {
      ko: [
        ['경주 문화 체험', '2024년 1학기 BUFS 지구촌축제의 경주 문화 체험(3월 29일)에서는 유학생과 한국인 학생이 함께 신라 한복을 입고 유적지를 둘러보고 황리단길에서 벚꽃을 구경했어요.'],
        ['전주 지구촌 수학여행', '2023학년도 전주 지구촌 수학여행(6월 22~23일, 1박 2일)에서는 한국인 재학생과 유학생이 짝을 이뤄 전통혼례 체험, 전주 비빔밥 만들기, 다도 체험, 자유 투어를 함께했어요. 새 모집은 국제교류처 공지에서 확인하세요.'],
      ],
      ja: [
        ['慶州での文化体験', '2024年度前期のBUFSグローバルフェスティバルの慶州文化体験（3月29日）では、留学生と韓国の学生が一緒に新羅の韓服を着て史跡を巡り、ファンリダンギルで桜を楽しみました。'],
        ['全州への文化研修', '2023年度の全州グローバル修学旅行（6月22〜23日、1泊2日）では、韓国人学生と留学生がペアになり、伝統婚礼体験、全州ビビンバ作り、茶道体験、自由見学を行いました。新規募集は国際交流処のお知らせで確認できます。'],
      ],
      en: [
        ['Gyeongju cultural trip', 'On the first-semester 2024 BUFS Global Festival trip to Gyeongju (March 29), international and Korean students tried on Silla-era hanbok, visited heritage sites, and saw cherry blossoms on Hwangridan-gil.'],
        ['Jeonju cultural visit', 'On the 2023 two-day Jeonju trip (June 22–23), Korean and international students paired up for a traditional wedding experience, Jeonju bibimbap making, a tea ceremony, and a free tour. Check the Office of International Affairs notices for new activities.'],
      ],
      links: [
        { url: 'https://oiaglobal.bufs.ac.kr/photo_gallery/54', ko: '경주 체험 후기', ja: '慶州文化体験の記録', en: 'Gyeongju trip report' },
        { url: 'https://oiaglobal.bufs.ac.kr/photo_gallery/47', ko: '전주 체험 후기', ja: '全州文化研修の記録', en: 'Jeonju trip report' },
      ],
    },
    funding: {
      ko: [
        ['입학 장학', '외국인 학부 입학 안내에는 첫 학기 등록금 감면 기준이 나와 있어요. TOPIK이나 영어 성적을 인정하는 항목은 지원 전공에 따라 감면율이 다를 수 있으니 해당 학기 모집요강과 함께 확인하세요.'],
        ['공개된 감면 예시', '학교 입학 안내의 장학 표에서 TOPIK 3급은 첫 학기 등록금 30%, 글로벌인재융합전공은 40% 감면으로 안내돼요. 본인 지원 학기의 모집요강에서 실제 적용 조건을 확인하세요. 이 표의 요건에는 TOPIK 3급 외에 IELTS 5.5, TOEFL 53도 나와 있어요.'],
        ['재학 중 장학', '국제교류처는 2024-2학기 TOPIK 장학금 신청 안내(접수 12월 23~30일)를 공지로 올렸어요. 이 공지만으로는 대상 자격이 확인되지 않으니, 본인 학기의 공지와 첨부 문서에서 대상과 접수 기간을 확인하세요.'],
      ],
      ja: [
        ['入学時の奨学金', '外国人向け学部入試案内に、初学期の授業料減免基準があります。TOPIKや英語の成績による減免率は出願する専攻で異なる場合があるため、該当学期の募集要項も確認してください。'],
        ['公開されている減免例', '大学の奨学金一覧では、TOPIK3級の場合、初学期の授業料は30％減免、国際学系（Division of International Studies）は40％減免と案内されています。実際の条件は出願学期の募集要項で確認してください。'],
        ['在学中の奨学金', '国際交流処は2024-2学期のTOPIK奨学金申請案内（受付12月23〜30日）をお知らせに掲載しました。この記事だけでは対象資格が確認できないため、該当学期のお知らせと添付書類で対象と受付期間を確認してください。'],
      ],
      en: [
        ['Admission scholarships', 'The international undergraduate admissions guide lists first-semester tuition waivers. Waivers based on TOPIK or English test scores can differ by program. Check the admissions guide for your intake.'],
        ['Example from the published table', 'BUFS lists a first-semester waiver of 30% for TOPIK level 3, or 40% in the Division of International Studies. Check the admissions guide for your intake for the applicable conditions.'],
        ['Scholarships after enrollment', 'The Office of International Affairs posted a TOPIK scholarship application notice for the 2024 second semester (applications December 23–30). The notice alone does not state eligibility, so check the notice and attachments for your own semester.'],
      ],
      links: [
        { url: 'https://oiaglobal.bufs.ac.kr/notice/260?sca=Incoming', ko: '2024-2학기 TOPIK 장학 공지 사례', ja: '2024年度後期TOPIK奨学金の案内例', en: '2024 semester 2 TOPIK scholarship notice example' },
      ],
    },
    notices: {
      ko: [
        ['학교생활과 교류 모집', '국제교류처 게시판의 Incoming 분류에서 졸업 준비, 기숙사, 국제학생회 모집 같은 공지를 찾을 수 있어요. 제목과 게시일을 함께 보고 적용 학기를 확인하세요.'],
        ['프로그램 찾기', '참가할 프로그램을 찾을 때는 제목 검색으로 Summer School이나 국제학생회 등을 입력하고, 공지에서 지원 대상과 마감일을 확인하세요.'],
        ['여름학교 모집 사례', '2026 BUFS 국제 여름학교는 7월 5~21일(17일간) 일정으로 부산외대 교류·협력 대학과 기관 재학생을 대상으로 영어·한국어 트랙을 안내했어요. 참가 대상은 행사별로 달라요.'],
      ],
      ja: [
        ['大学生活や交流の募集', '国際交流処の掲示板の「Incoming」には、卒業準備、学生寮、国際学生会の募集などがあります。見出しと掲載日を見て、対象学期を確認しましょう。'],
        ['プログラムを探す', '参加先を探す場合は、Summer Schoolや国際学生会の名称で検索し、対象者と締切を確認してください。'],
        ['サマースクールの募集例', '2026年のBUFS国際サマースクールは7月5日〜21日（17日間）の日程で、釜山外大の提携大学・機関の在学生を対象に英語と韓国語のコースが案内されました。参加条件はプログラムによって異なります。'],
      ],
      en: [
        ['Campus and exchange notices', 'The Incoming category covers graduation guidance, dormitory updates, and International Students’ Association recruitment. Check the semester and posting date.'],
        ['Find activities', 'Try searching for “Summer School” or the International Students’ Association, then open the notice to check eligibility and deadlines.'],
        ['Summer school example', 'The 2026 BUFS International Summer School ran July 5–21 (17 days), with English and Korean tracks for students enrolled at BUFS partner universities and institutions. Eligibility varies by program.'],
      ],
      links: [
        { url: 'https://oiaglobal.bufs.ac.kr/notice/142?sca=Incoming', ko: '부산외대 졸업 준비 안내', ja: '釜山外大 卒業準備案内', en: 'BUFS graduation preparation guide' },
        { url: 'https://oiaglobal.bufs.ac.kr/notice/332?sca=Incoming', ko: '2026년 여름학교 모집 사례', ja: '2026年のサマースクール募集例', en: '2026 summer school notice' },
      ],
    },
    registration: {
      ko: [
        ['등록 기한', '한국에서 90일을 초과해 체류하는 외국인은 원칙적으로 입국일부터 90일 이내에 외국인등록을 해야 해요.'],
        ['준비 서류', '여권, 신청서, 6개월 이내 증명사진(BUFS 안내는 3.5×4.5cm 흰 배경), 입국 후 발급한 재학증명서, 기숙사 거주 확인서나 임대차계약서 등 거주 증빙을 준비하세요. BUFS 안내에는 수수료 30,000원과 결핵 검진 기록도 적혀 있고, 공식 체류 안내는 결핵 검진서를 대상자만 내는 서류로 설명해요. 추가 서류와 수수료는 신청 전에 다시 확인하세요.'],
        ['학교 단체 신청', '부산외대는 국제학생지원팀을 통해 학기 초 단체 신청을 안내해요. 이번 학기에 이용할 수 있는 일정과 제출 방법은 학교 공지에서 확인하세요.'],
        ['이사하면 15일 안에', 'Study in Korea는 체류지가 바뀌면 15일 이내에 신고하라고 안내해요. 지키지 않으면 100만 원 이하의 벌금이 부과될 수 있다고 안내해요.'],
      ],
      ja: [
        ['登録期限', '韓国に90日を超えて滞在する外国人は、原則として入国日から90日以内に外国人登録が必要です。'],
        ['必要書類', 'パスポート、申請書、6か月以内の証明写真（釜山外大の案内では3.5×4.5cm、白背景）、入国後に発行された在学証明書、寮の証明書や賃貸借契約書などの住居証明を準備します。釜山外大の案内には手数料30,000ウォンと結核検診の記録も記載されていますが、公式の在留案内では結核検診書は対象者のみです。追加書類や手数料は申請前に再確認してください。'],
        ['大学の団体申請', '釜山外大では学期初めの団体申請を留学生支援チームが案内しています。利用できる日程と提出方法は、その学期のお知らせで確認しましょう。'],
        ['引っ越したら15日以内に', 'Study in Koreaは、滞在先が変わったら15日以内に届け出るよう案内しています。守らない場合、100万ウォン以下の罰金が科されることがあると案内されています。'],
      ],
      en: [
        ['Registration deadline', 'Foreign nationals staying in Korea for more than 90 days generally need to register within 90 days of arrival.'],
        ['What to prepare', 'Gather your passport, application, a photo taken within six months (BUFS specifies 3.5 × 4.5 cm, white background), an enrollment certificate issued after arrival, and proof of address, such as a dormitory certificate or lease. BUFS lists a KRW 30,000 fee and a TB check-up record; the official residence guide says the TB certificate applies only to targeted applicants. Check additional documents and fees again before applying.'],
        ['University group application', 'The BUFS International Student Support Team lists a group application at the start of the semester. Check your semester’s notice for dates and submission details.'],
        ['Moving? Report within 15 days', 'Study in Korea says to report a change of address within 15 days. Failing to do so can lead to a fine of up to KRW 1,000,000.'],
      ],
      links: [
        { url: 'https://oiaglobal.bufs.ac.kr/arc', ko: '부산외대 외국인등록 안내', ja: '釜山外大 外国人登録案内', en: 'BUFS residence card guide' },
      ],
    },
    embassy: {
      ko: [
        ['내 나라 공관 찾기', '외교부 주한공관주소록의 국가명 검색으로 공관을 찾고 주소와 전화번호를 확인하세요. 영문 외교부 사이트에서는 Foreign Missions in ROK를 선택할 수 있어요.'],
        ['연락 전 확인', '여권 업무가 필요하면 관할 공관에 제출 서류와 방문 예약 여부를 먼저 문의하세요.'],
      ],
      ja: [
        ['自国の公館を探す', '韓国外務省の在韓公館名簿で国名を検索し、住所と電話番号を確認します。英語版では「Foreign Missions in ROK」を選べます。'],
        ['来館前に確認', 'パスポートの手続きでは、必要書類や来館予約の要否を管轄の公館に問い合わせてください。'],
      ],
      en: [
        ['Find your country’s mission', 'Search the Korean foreign ministry directory by country and check the listed address and telephone number. The English site has a Foreign Missions in ROK option.'],
        ['Before you visit', 'Ask the responsible mission which documents you need for passport services and whether you need to book an appointment.'],
      ],
      links: [
        { url: 'https://www.mofa.go.kr/eng/nation/m_4902/list.do', ko: '외교부 공관 찾기 영문 안내', ja: '韓国外務省 公館検索（英語）', en: 'MOFA mission search in English' },
      ],
    },
    insurance: {
      ko: [
        ['가입이 시작되는 때', 'Study in Korea 안내에서는 D-2 최초 입국자는 외국인등록일부터, 일반연수 D-4는 입국 6개월 뒤를 가입 시점으로 안내해요. 6개월 이상 체류하는 유학생은 지역가입자로 자동 가입된다고 안내해요. 본인의 세부 체류자격과 등록 상태로 적용일을 확인하세요.'],
        ['고지서와 납부', '건강보험 가입 대상이 되면 별도 신청 없이 등록돼요. 등록한 주소로 오는 안내와 고지서를 확인하고, 학교 안내에서 자동이체 등 납부 방법을 확인할 수 있어요. 학교 안내에 따르면 보험료를 내지 않으면 보험 서비스를 받을 수 없고 체류 연장에도 불리할 수 있어요.'],
      ],
      ja: [
        ['加入が始まる時期', 'Study in Koreaでは、D-2で初めて入国した場合は外国人登録日、一般研修D-4の場合は入国から6か月後が加入の目安です。6か月以上滞在する留学生は地域加入者として自動的に加入すると案内されています。在留資格の区分と登録状況に応じた適用日を確認してください。'],
        ['案内と支払い', '加入対象となると個別の申請なしで登録されます。登録住所に届く案内や納付書を確認し、大学の案内で口座振替などの支払い方法を確認しましょう。大学の案内によると、保険料が未納だと保険サービスを受けられず、在留期間の延長にも不利になることがあります。'],
      ],
      en: [
        ['When coverage starts', 'Study in Korea lists the foreigner registration date for initial D-2 entrants and six months after entry for general training D-4. Students staying more than six months are enrolled automatically as regional subscribers. Confirm the date for your exact status and registration situation.'],
        ['Notices and payments', 'Eligible students are generally enrolled automatically. Look for the notice and bill at your registered address. BUFS explains payment options such as automatic debit, and warns that unpaid premiums mean no insurance services and can hurt a visa extension.'],
      ],
      links: [
        { url: 'https://oiaglobal.bufs.ac.kr/NH', ko: '부산외대 건강보험 납부 안내', ja: '釜山外大 健康保険の支払い案内', en: 'BUFS health insurance payment guide' },
      ],
    },
    food: {
      ko: [
        ['부산대 주변', '부산대역 1번 출구에서 장전제일교회 뒤까지 이어지는 부리단길(구청 목록 약 144곳)은 카페와 외국 음식점이 많고, 부산대 북문 쪽 북맛골(19곳)은 밥집 중심의 작은 골목이에요.'],
        ['범어사역 주변', '범어사역 5번 출구에서 범어사 사거리로 이어지는 범리단길에는 식당과 카페가 있어요(구청 목록 24곳).'],
        ['금정산성 먹거리촌', '금정산성 쪽 금성동 먹거리촌(약 90곳)은 흑염소 불고기, 오리고기, 도토리묵, 막걸리 같은 전통 먹거리로 안내돼요.'],
      ],
      ja: [
        ['釜山大周辺', '釜山大駅1番出口から長箭第一教会の裏まで続くプリダンギル（区の一覧で約144店）にはカフェや外国料理店が多く、北門近くのブンマッコル（19店）は食堂中心の小さな路地です。'],
        ['梵魚寺駅周辺', '梵魚寺駅5番出口と梵魚寺交差点を結ぶポムリダンギルには食堂やカフェがあります（区の一覧で24店）。'],
        ['金井山城の飲食街', '金城洞のグルメ街（約90店）は、黒ヤギの焼肉、鴨料理、どんぐりの寒天寄せ、マッコリなどの伝統料理として案内されています。'],
      ],
      en: [
        ['Near Pusan National University', 'Buridan-gil runs from Pusan National University Station Exit 1 to behind Jangjeon Jeil Church (about 144 businesses on the district list) with many cafés and international restaurants. Bukmatgol by the university’s north gate (19 businesses) is a small lane centered on meal restaurants.'],
        ['Near Beomeosa Station', 'Follow Beomridan-gil between Beomeosa Station Exit 5 and Beomeosa Intersection for restaurants and cafés (24 businesses on the district list).'],
        ['Geumjeongsanseong food village', 'The Geumseong-dong food village near the fortress (about 90 businesses) is listed for traditional foods such as black goat bulgogi, duck, acorn jelly, and makgeolli.'],
      ],
    },
    outing: {
      ko: [
        ['오륜본동 산책', '오륜본동 안쪽의 땅뫼산 황토숲길은 황토길, 흙길, 편백나무 숲으로 이뤄져 있고, 길이 끝나면 이어지는 수변 데크에서 산과 물을 함께 볼 수 있어요. 구청의 회동수원지 투어 안내는 이 구간을 7곳 중 5~6번째로 소개해요.'],
        ['다른 출발점', '상현마을은 갈맷길 8코스의 시작점이에요. 구청 안내에는 금정구 마을버스 3-1번 상현마을 정류장이 나와 있으니 출발 전에 운행을 확인하세요.'],
      ],
      ja: [
        ['五倫本洞からの散歩', '五倫本洞のタンメ山の黄土の森の道は、黄土の道、土の道、ヒノキの林でできており、道が終わると続く水辺のデッキから山と水を一緒に眺められます。区の回東水源池ツアー案内では、7か所のうち5・6番目として紹介されています。'],
        ['別の出発地点', 'サンヒョン村はカルメッキル第8コースの起点です。金井区の案内ではマウルバス3-1番のサンヒョン村停留所が紹介されています。出発前に運行を確認してください。'],
      ],
      en: [
        ['Walk from Oryunbon-dong', 'The Ttangmoesan trail has clay and dirt paths and a cypress woodland; where it ends, a deck gives views of mountain and water. The district’s Hoedong Reservoir tour lists these as stops 5 and 6 of 7.'],
        ['An alternative start', 'Sanghyeon Village is the start of Galmaet-gil Course 8. Geumjeong District lists local bus 3-1 to Sanghyeon Village. Check service before leaving.'],
      ],
    },
    festival: {
      ko: [
        ['행사 장소', '2026년에는 10월 16~18일 금정산성과 금정산성광장 일원에서 열렸어요. 방문할 해의 공지에서 행사장과 교통 안내를 확인하세요.'],
        ['함께 열리는 행사', '2026년에는 글쓰기 행사인 제29회 금정백일장(10월 17일)이 함께 열렸어요. 체험에 참여하고 싶다면 해당 연도의 참가자 모집 공지에서 신청 방법을 확인하세요.'],
      ],
      ja: [
        ['開催場所', '2026年は10月16〜18日に金井山城と金井山城広場の一帯で開催されました。訪問する年のお知らせで会場とアクセスを確認してください。'],
        ['関連イベント', '2026年には作文行事の第29回「金井白日場」（10月17日）も開催されました。体験に参加したい場合は、その年の募集案内で申込方法を確認しましょう。'],
      ],
      en: [
        ['Festival venue', 'The 2026 edition ran October 16–18 at Geumjeongsanseong Fortress and the surrounding plaza. Check the notice for the year you are visiting for venues and transport.'],
        ['Related activities', 'The 2026 festival also hosted the 29th Geumjeong writing contest (October 17). For hands-on programs, check that year’s recruitment notice and registration instructions.'],
      ],
      links: [
        { url: 'https://www.geumjeong.go.kr/festival/board/view.geumj?boardId=BBS_0000176&dataSid=981818&menuCd=DOM_000001103001000000&paging=ok&startPage=1', ko: '2026년 금정백일장 안내 사례', ja: '2026年の作文行事の案内例', en: '2026 writing contest notice' },
      ],
    },
    work: {
      ko: [
        ['가능한 일과 시간', '먼저 국제학생지원팀에 본인의 체류자격, 학년, 한국어 성적에 따라 가능한 업종과 근무 시간 범위를 확인하세요. Study in Korea 안내 표에는 어학연수 등 일부 체류자격은 6개월이 지난 뒤부터, 학부 3~4학년은 TOPIK 4급 또는 이에 준하는 성적이 필요하다고 나와 있어요.'],
        ['신청 준비', '공식 안내의 서류 목록에는 여권, 외국인등록증, 신청서, 시간제취업 확인서(학교 유학생 담당자 확인), 표준근로계약서, 사업자등록증 사본, 한국어 능력 증빙(해당 시) 등이 나와요. 성적·출석 증명서와 추가 서류가 필요한지는 신청 전에 확인하세요.'],
        ['근무 시작 전 허가', '필요 서류를 온라인 또는 관할 출입국 기관으로 제출한 뒤, 허가가 필요한 경우 승인된 근무처와 조건을 확인하고 일을 시작하세요. 허가 없이 일하거나 허가 조건을 어기면 법에 따라 처벌받을 수 있다고 안내돼요.'],
      ],
      ja: [
        ['働ける仕事と時間', 'まず留学生支援チームに、在留資格、学年、韓国語能力に応じて認められる業種や就労時間を確認してください。Study in Koreaの案内表では、語学研修など一部の在留資格は6か月経過後から、学部3〜4年生はTOPIK4級またはそれに準ずる成績が必要とされています。'],
        ['申請前の準備', '公式案内の書類一覧には、パスポート、外国人登録証、申請書、時間制就業確認書（大学の留学生担当者の確認）、標準雇用契約書、事業者登録証の写し、韓国語能力の証明（該当者）などが挙げられています。成績・出席証明書や追加書類の要否は申請前に確認してください。'],
        ['働く前に許可を確認', '必要書類をオンラインまたは管轄の出入国機関に提出し、許可が必要な場合は承認された勤務先と条件を確認してから働き始めましょう。許可なく働いたり許可条件に違反したりすると、法律により処罰されることがあると案内されています。'],
      ],
      en: [
        ['Eligible work and hours', 'Ask the International Student Support Team which jobs and working hours are allowed for your residence status, year of study, and Korean proficiency. The Study in Korea table lists a six-month wait for some statuses such as language training, and TOPIK level 4 or equivalent for years 3–4 of a bachelor’s degree.'],
        ['Prepare the application', 'The official document list includes your passport, residence card, application form, a part-time employment confirmation (confirmed by the university’s international student adviser), a standard employment contract, the employer’s business registration copy, and Korean proficiency proof where applicable. Check whether a grade or attendance certificate or other documents are needed before applying.'],
        ['Check approval before starting', 'Submit your documents online or to the appropriate immigration office. If authorization is required, confirm the approved workplace and conditions before starting. Working without permission or breaking its conditions can be punished by law, according to the guide.'],
      ],
      links: [
        { url: 'https://www.hikorea.go.kr/', ko: '하이코리아 출입국 민원', ja: 'Hi Korea 出入国手続き', en: 'Hi Korea immigration services' },
        { url: 'https://www.studyinkorea.go.kr/ko/life/residenceAndStayInfo.do', ko: 'Study in Korea 시간제취업 안내', ja: 'Study in Korea アルバイト（時間制就業）案内', en: 'Study in Korea part-time work guide' },
      ],
    },
  },
  videos: {
    bus: { src: 'assets/bufs-bus.mp4', captions: { ko: '', ja: '' } },
    campus: {
      src: 'assets/bufs-aerial-zones.mp4',
      localizedSources: {
        ja: 'assets/bufs-aerial-zones-ja.mp4',
        en: 'assets/bufs-aerial-zones-en.mp4',
      },
      autoplay: true,
      poster: 'assets/bufs-aerial-poster.jpg',
      captions: { ko: '', ja: '' },
    },
  },
  interviewQuestions: {
    en: [
      'What brought you to BUFS?',
      'What was the hardest part of living in Korea?',
      'What is the most beautiful place you visited in Busan?',
      'What is your favorite spot on campus?',
      'What advice would you give students coming to Korea?',
    ],
    ko: [
      '부산외대에 오게 된 이유는 무엇인가요?',
      '한국 생활에서 가장 힘들었던 점은 무엇인가요?',
      '부산에서 가장 아름답다고 느낀 곳은 어디인가요?',
      '학교에서 가장 좋아하는 장소는 어디인가요?',
      '한국에 오는 유학생들에게 어떤 조언을 하고 싶나요?',
    ],
    ja: [
      '釜山外国語大学に留学したきっかけは何ですか？',
      '韓国での生活で一番大変だったことは何ですか？',
      '釜山で一番きれいだと感じた場所はどこですか？',
      '大学で一番好きな場所はどこですか？',
      'これから韓国に留学する人に、どんなアドバイスをしたいですか？',
    ],
  },
  interviews: [
    {
      name: '에맛몬',
      flag: 'mm',
      en: {
        country: 'Myanmar',
        preview: 'Social gatherings took getting used to, so learn about Korean culture before you come.',
        answers: [
          'My professor recommended BUFS. They told me the university had good facilities and was a great place to study. That advice helped me decide to come here.',
          'Getting used to after-event gatherings was the hardest part. I wasn’t used to the lively atmosphere when everyone got together over drinks. It took time to feel comfortable in those settings.',
          'The observatory at the science museum in Gijang. I still remember the day I saw the constellations there. It’s where I’d send anyone looking for somewhere to visit in Busan.',
          'I think the terrace in front of Building A is the prettiest spot. You can see the whole Namsan area from there. Looking out over that open view always clears my head.',
          'Learn some Korean before you arrive. Even at a university that specializes in foreign languages, most conversations on campus are in Korean. I’d also read up on Korean culture and look through the majors. There’s plenty to study beyond languages, so thinking about what interests you can make it easier to choose.',
        ],
      },
      ko: {
        country: '미얀마',
        preview: '뒤풀이가 낯설어 한국 문화 공부를 권해요.',
        answers: [
          '교수님이 부산외대를 추천해 주셨어요. 학교 시설이 잘 갖춰져 있어서 공부하기 좋은 곳이라고 말씀해 주셨는데, 그 조언이 부산외대로 유학을 오기로 결정하는 데 큰 도움이 됐어요.',
          '저는 뒤풀이 문화에 적응하는 게 가장 어려웠어요. 여럿이 모여 술을 마시고 활발하게 어울리는 분위기가 저한테는 낯설었어요. 그런 자리에 익숙해지는 게 쉽지는 않았어요.',
          '기장과학관 천문대요. 거기서 별자리를 봤던 날이 아직도 좋은 기억으로 남아 있어요. 부산에서 어디를 가 보면 좋겠냐고 물으면 그곳을 추천하고 싶어요.',
          '저는 A동 앞 테라스가 가장 아름답다고 생각해요. 테라스에 서면 남산 일대가 한눈에 들어오거든요. 탁 트인 풍경을 보고 있으면 마음도 같이 뻥 뚫리는 기분이에요.',
          '한국어를 미리 배워 오면 좋아요. 외국어대학교여도 학교에서 사람들과 이야기할 때는 대부분 한국어를 쓰거든요. 한국 문화도 미리 알아보고, 학교에 어떤 전공이 있는지 살펴보면 좋겠어요. 언어 외에도 다양한 전공이 있으니 내가 무엇을 공부하고 싶은지 생각해 보고 오면 전공을 고르는 데 도움이 될 거예요.',
        ],
      },
      ja: {
        country: 'ミャンマー',
        preview: '打ち上げに戸惑い、韓国文化の予習を勧めます。',
        answers: [
          '先生が釜山外国語大学を勧めてくださいました。設備が整っていて勉強しやすい大学だと聞き、留学先を決めるうえでとても参考になりました。',
          '一番大変だったのは、打ち上げの文化に慣れることです。みんなでお酒を飲みながらにぎやかに交流する雰囲気が私には新鮮で、そういう場に慣れるのには時間がかかりました。',
          '機張の科学館にある天文台です。そこで星座を見た日は、今でもいい思い出です。釜山でどこに行けばいいか聞かれたら、そこを勧めたいです。',
          'A棟前のテラスが一番きれいだと思います。テラスに立つと南山一帯が見渡せるんです。広々とした景色を眺めていると、気持ちまで晴れるような気がします。',
          '韓国語は来る前に勉強しておくといいですよ。外国語大学でも、学内で話すときはたいてい韓国語を使うからです。韓国の文化や大学の専攻についても、先に調べてみてください。語学のほかにもいろいろな専攻があるので、何を学びたいか考えておくと、専攻を選ぶときに役立つと思います。',
        ],
      },
    },
    {
      name: '하메드사베리 시와',
      flag: 'ir',
      en: {
        country: 'Iran',
        preview: 'Food took some getting used to, and I recommend looking into how you choose a major.',
        answers: [
          'I wanted to go to university in Busan, so I applied for a scholarship and started looking at schools. I spoke with a fellow Iranian who was already studying at BUFS, and hearing about their experience helped me decide to come here.',
          'Korean food wasn’t to my taste, which made things difficult. I also found that what I wanted to say often didn’t come across the way I intended. Between those two things, it took me a while to settle into university life.',
          'Beomeosa Temple in autumn stands out to me. It was beautiful watching the leaves fall. It’s a lovely place to take a walk with friends and get a closer look at Korean temple culture.',
          'I think the whole campus is beautiful, surrounded by mountains. I especially like how the buildings fit into the landscape. I also appreciated how easy it was to get around by shuttle bus or public transit.',
          'Look into how the university lets you choose a major after enrolling. Also check what activities are available outside class and how to join. It’s easier to find something you’re interested in and take part if you know your options before you arrive.',
        ],
      },
      ko: {
        country: '이란',
        preview: '음식은 힘들었고 자유전공은 미리 살펴봐요.',
        answers: [
          '부산에 있는 대학에 가고 싶어서 장학금을 신청한 뒤 학교를 알아봤어요. 그때 부산외대에 다니고 있던 이란 출신 선배에게 조언을 들을 수 있었어요. 이미 그 학교에서 생활하고 있는 선배의 이야기를 듣고 부산외대로 오게 됐어요.',
          '한국 음식이 제 입맛에 잘 맞지 않아서 힘들었어요. 사람들과 대화할 때도 제가 하고 싶은 말이 의도한 대로 전달되지 않는 경우가 많았어요. 그런 일이 겹치다 보니 대학 생활에 적응하는 데 시간이 좀 걸렸어요.',
          '가을에 갔던 범어사가 가장 기억에 남아요. 단풍잎이 떨어지는 풍경이 정말 아름다웠어요. 친구들과 천천히 산책하기에도 좋고 한국의 사찰 문화를 가까이에서 볼 수 있어서 추천하고 싶어요.',
          '저는 산으로 둘러싸인 캠퍼스 전체가 아름답다고 생각해요. 학교 건물과 주변 자연이 잘 어우러져 있어서 그 풍경이 특히 마음에 들어요. 셔틀버스나 대중교통을 이용하기 편한 점도 학교생활을 하면서 만족스러웠어요.',
          '자유전공 제도를 어떻게 이용할 수 있는지 미리 알아두면 좋겠어요. 비교과 프로그램에는 어떤 활동이 있고 어떻게 참여하는지도 한 번 살펴보세요. 학교에 와서 할 수 있는 활동을 미리 알아두면 관심 있는 걸 찾아 참여하기가 한결 쉬울 거예요.',
        ],
      },
      ja: {
        country: 'イラン',
        preview: '食事に苦労し、専攻選びの制度は下調べを勧めます。',
        answers: [
          '釜山の大学に行きたくて、奨学金に応募してから大学を探しました。そのとき、釜山外国語大学に通っていたイラン出身の先輩に相談できたんです。実際に通っている先輩の話を聞いて、この大学に決めました。',
          '韓国の食事が口に合わず、大変でした。人と話していても、言いたいことが思ったように伝わらないことがよくありました。そういうことが重なって、大学生活に慣れるまで少し時間がかかりました。',
          '秋に訪れた梵魚寺が一番印象に残っています。紅葉した葉が舞い落ちる景色が本当にきれいでした。友達とのんびり散歩するのにもよく、韓国の寺院文化を身近に感じられるのでおすすめです。',
          '山に囲まれたキャンパス全体がきれいだと思います。大学の建物と周りの自然がよく調和していて、その景色が特に好きです。シャトルバスや公共交通機関を利用しやすいところも、大学生活を送るうえでよかったです。',
          '専攻を入学後に選ぶ制度の利用方法を調べておくといいと思います。授業以外にどんな活動があり、どうすれば参加できるかも見てみてください。入学前に知っておくと、自分が興味を持てる活動を見つけて参加しやすくなりますよ。',
        ],
      },
    },
    {
      name: '딜푸자 조키르존 키지',
      flag: 'uz',
      en: {
        country: 'Uzbekistan',
        preview: 'Studying in Korean was challenging, so I recommend learning some before you arrive.',
        answers: [
          null,
          'I didn’t notice a big cultural difference. Korean was the biggest challenge in my studies. I wasn’t used to the language yet, which made studying difficult.',
          'I’d recommend Haeundae and Gwangalli beaches. There are lots of good restaurants and cafés nearby, so they’re great places to go with friends. My favorite time to go is in the evening, when you can take a slow walk by the sea together.',
          'I think the university library is the nicest spot. It’s well set up and has good heating and air conditioning, so it was always comfortable. I went there often.',
          'Try to learn at least a little Korean before you come. In everyday campus life, you’ll usually speak Korean more often than English. Studying in advance helps with your coursework and makes it easier to start a conversation or get to know people.',
        ],
      },
      ko: {
        country: '우즈베키스탄',
        preview: '한국어로 공부가 힘들어 미리 배우길 권해요.',
        answers: [
          null,
          '문화 차이는 크게 느끼지 않았어요. 공부할 때는 한국어가 가장 큰 어려움이었어요. 한국어가 아직 익숙하지 않다 보니 공부하는 데 불편한 점이 많았어요.',
          '해운대와 광안리 해수욕장을 추천하고 싶어요. 주변에 맛집과 카페가 많아서 친구들과 같이 가기 좋아요. 저녁에 친구들과 바다를 보면서 천천히 걸어 보세요. 제가 특히 추천하고 싶은 시간이에요.',
          '저는 학교 도서관이 가장 예쁘다고 생각해요. 시설이 잘 꾸며져 있고 냉난방도 잘돼서 편하게 이용할 수 있었어요. 그래서 학교에서 자주 찾는 곳이었어요.',
          '유학을 오기 전에 한국어를 조금이라도 공부해 오면 좋겠어요. 학교생활을 하다 보면 영어보다 한국어로 이야기하는 일이 많거든요. 미리 배워 두면 공부할 때도 도움이 되고, 친구들에게 먼저 말을 걸거나 친해지기도 한결 편할 거예요.',
        ],
      },
      ja: {
        country: 'ウズベキスタン',
        preview: '勉強で韓国語に苦労し、事前に学ぶことを勧めます。',
        answers: [
          null,
          '文化の違いはあまり感じませんでした。勉強するうえで一番大変だったのは韓国語です。まだ韓国語に慣れていなかったので、勉強で困ることが多かったです。',
          '海雲台と広安里のビーチをおすすめします。周辺にはおいしいお店やカフェが多く、友達と行くのにぴったりです。夕方、友達と海を眺めながらのんびり歩いてみてください。私が特におすすめしたい時間帯です。',
          '大学の図書館が一番きれいだと思います。設備が整っていて、冷暖房もよく効いているので快適でした。学内でよく足を運ぶ場所でしたね。',
          '留学前に韓国語を少しでも勉強しておくといいですよ。大学生活では、英語よりも韓国語で話す機会が多いからです。先に学んでおくと勉強にも役立ちますし、友達に自分から話しかけたり、仲良くなったりしやすいと思います。',
        ],
      },
    },
  ],
};
