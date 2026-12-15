// 기술 스택: 빌드 도구 없는 바닐라 JavaScript(ES2020+). 화면 문구(ko/ja/en)와 언어 전환,
// 해시(#prepare/visa 등) 기반 장면 이동, 서류철·책 렌더링, 쪽 넘김(Web Animations API),
// 장면 전환(View Transitions API), 인트로 제목 필기 애니메이션(SVG mask)을 맡는다.
const copy = {
  ko:{skip:'본문으로 건너뛰기',title:'부산외대에서 만나는 하루',navSchool:'학교 정보',navSupport:'유학생 지원',navLife:'생활 정보',navStories:'인터뷰',intro:'부산외국어대학교에서 시작하는 새로운 일상,<br>학교와 금정구에서 만나는 유학 생활을 소개합니다.',station:'남산역 또는 범어사역',university:'부산외대',videoPending:'영상 준비 중',busTitle:'버스로 부산외대 가는 길',airTitle:'하늘에서 보는 부산외대',busLink:'카카오맵에서 노선·실시간 위치 보기',mapLink:'캠퍼스 지도 보기',stories:'유학생의 이야기',storiesEmpty:'인터뷰 내용을 준비하고 있습니다.',explore:'더 알아보기',exploreIntro:'부산외대와 금정구에서의 생활에 도움이 되는 정보를 확인하세요.',sourceNote:'각 항목은 공식 안내로 연결됩니다. 일정과 운영 내용은 변경될 수 있습니다.',footer:'부산외대에서 만나는 하루 · 유학생 안내 프로젝트',official:'부산외대 국제교류처 ↗',nav:'주요 메뉴',language:'언어 선택',school:'학교 둘러보기'},
  ja:{skip:'本文へスキップ',title:'釜山外国語大学で出会う一日',navSchool:'大学情報',navSupport:'留学生サポート',navLife:'生活情報',navStories:'インタビュー',intro:'釜山外国語大学から始まる新しい日常。<br>大学と金井区での留学生活をご紹介します。',station:'南山駅または梵魚寺駅',university:'釜山外大',videoPending:'動画準備中',busTitle:'バスで大学へ行く道',airTitle:'空から見る釜山外大',busLink:'カカオマップで路線・現在地を見る',mapLink:'キャンパスマップを見る',stories:'留学生の声',storiesEmpty:'インタビューを準備しています。',explore:'もっと詳しく',exploreIntro:'釜山外国語大学と金井区での生活に役立つ情報をご案内します。',sourceNote:'各項目は公式案内へのリンクです。日程や内容は変更される場合があります。',footer:'釜山外国語大学で出会う一日 · 留学生案内プロジェクト',official:'釜山外大 国際交流処 ↗',nav:'メインメニュー',language:'言語選択',school:'大学を見てみる'}
};
copy.en = {
  skip: 'Skip to content',
  title: 'A Day at BUFS',
  navSchool: 'Campus',
  navSupport: 'Student support',
  navLife: 'Local life',
  navStories: 'Interviews',
  intro: 'What is it like to study at Busan University of Foreign Studies?<br>Explore the campus and get to know life in Geumjeong.',
  station: 'Namsan or Beomeosa Station',
  university: 'BUFS',
  videoPending: 'Video coming soon',
  busTitle: 'Getting to BUFS by bus',
  airTitle: 'BUFS from above',
  busLink: 'Route and live buses on Kakao Map',
  mapLink: 'View the campus map',
  stories: 'International student stories',
  storiesEmpty: 'Interviews are being prepared.',
  explore: 'Useful links',
  exploreIntro: 'Find official information on applying, campus life, and exploring Geumjeong.',
  sourceNote: 'These links lead to official resources. Dates and details may change.',
  footer: 'A Day at BUFS · International Student Guide',
  official: 'BUFS Office of International Affairs ↗',
  nav: 'Main navigation',
  language: 'Language',
  school: 'Explore the campus',
  tour: 'Explore campus',
  visit: 'Planning your first visit?',
  busIllustration: 'Illustrative image',
  campusPhoto: 'Namsan Campus plaza in the afternoon',
  campusMorning: 'Namsan Campus below Geumjeongsan in the morning',
  photoControls: 'Choose a campus photo',
  afternoon: 'Afternoon plaza',
  morning: 'Morning campus',
  pausePhotos: 'Pause slideshow',
  playPhotos: 'Play slideshow',
  credits: 'Image, map, and logo credits',
  overviewCredit: 'Campus overview photo · Busan University of Foreign Studies (2013)',
  plazaCredit: 'Campus plaza photo · Donggeon (2015)',
  logoCredit: 'Logo · Busan University of Foreign Studies',
  cropCredit: 'The original photos may appear cropped depending on screen size.',
  busGuide: 'Village bus Geumjeong-gu 3 loops from the BUFS campus to Namsan Station and back. Board at Beomeosa Station exit 3 or Namsan Station exit 3.', busTimesTitle: 'Geumjeong-gu 3 at a glance', busFirstLabel: 'First bus', busLastLabel: 'Last bus', busGapLabel: 'Every', busGapValue: 'about 10 minutes', busStopsLabel: 'Stops', busStops: 'BUFS Geonhak Hall → BUFS Main Gate → Oeseong Residence → Beomeosa Stn. exit 3 → Namsan Stn. exit 3 (turns) → Geumsan Villa → BUFS Main Gate → BUFS Geonhak Hall', busSource: 'Kakao Map (data from Busan City), checked 14 Dec 2026. Times can change; check real-time arrivals before you go.',
  mapGuide: 'The pin on the map in the upper right follows the area shown in the video.',
  zoneCredit: 'Video zones · Official BUFS campus map',
  mapCredit: 'Video map · © OpenStreetMap contributors (ODbL)', terrainPhotoCredit: 'Flight scene ground photo · EOxCloudless by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2021)', terrainHeightCredit: 'Flight scene elevation · Terrain Tiles on AWS (Mapzen; SRTM, NASADEM and others)', buildingCredit: 'Flight scene buildings · © OpenStreetMap contributors (ODbL)',
  campusGroup: 'Studying at BUFS',
  lifeGroup: 'Life in Geumjeong',
  videoError: 'The video could not load. You can find campus information using the link below.',
  allInterviews: 'Read the full interview',
  backToStories: 'Back to the main page',
  interviewPeople: 'Jump to an interview',
  bufs: 'BUFS Office of International Affairs',
  district: 'Geumjeong District Office',
  newTab: 'Opens in a new tab',
  pendingAnswer: '[Answer pending confirmation]',
};

const guideCopy = {
  ko: {
    findGuide: '유학 정보 찾기', guideLabel: '유학 정보 검색', searchGuide: '검색',
    guideSuggestions: '자주 찾는 정보', resetGuide: '전체 보기', placeholder: '기숙사 준비물, 축제 일정 등',
    shortcuts: ['유학 비자', '시간표', '아르바이트'], sourceLink: '공식 안내 보기',
    guideCurrent: '최신 날짜와 비용은 각 답변의 공식 안내에서 확인할 수 있어요.',
    resultCount: count => `관련 안내 ${count}건`,
    noResults: '맞는 안내를 찾지 못했어요. 검색어를 바꾸거나 전체 안내를 확인해 보세요.',
    exploreIntro: '입학 준비, 기숙사, 금정구 생활에 대해 검색하거나 아래 안내를 펼쳐 보세요.',
    sourceNote: '각 답변에서 공식 원문을 열 수 있어요. 일정과 비용은 원문에서 확인하세요.',
  },
  ja: {
    findGuide: '留学情報を探す', guideLabel: '留学情報を検索', searchGuide: '検索',
    guideSuggestions: 'よく探される情報', resetGuide: 'すべて表示', placeholder: '寮の持ち物、祭りの日程など',
    shortcuts: ['留学ビザ', '時間割', 'アルバイト'], sourceLink: '公式案内を見る',
    guideCurrent: '最新の日程や費用は各回答の公式案内で確認してください。',
    resultCount: count => `関連情報 ${count}件`,
    noResults: '該当する案内が見つかりませんでした。検索語を変えるか、すべての案内をご覧ください。',
    exploreIntro: '出願準備や学生寮、金井区での生活について検索するか、下の案内を開いてください。',
    sourceNote: '各回答から公式案内を開けます。日程や費用は公式案内で確認してください。',
  },
  en: {
    findGuide: 'Find student information', guideLabel: 'Search the student guide', searchGuide: 'Search',
    guideSuggestions: 'Popular topics', resetGuide: 'Show all', placeholder: 'Dorm essentials, festival dates, and more',
    shortcuts: ['Student visa', 'Timetable', 'Part-time work'], sourceLink: 'View official information',
    guideCurrent: 'Check the official source in each answer for current dates and fees.',
    resultCount: count => `${count} related ${count === 1 ? 'result' : 'results'}`,
    noResults: 'No matching guides. Try a different search or show all guides.',
    exploreIntro: 'Search for admissions, housing, and life in Geumjeong, or open a guide below.',
    sourceNote: 'Each answer links to an official source. Check that source for current dates and fees.',
  },
};

const journeyCopy = {
  ko: {
    journeyTitle: '부산외대로 가는 여정', journeyIntro: '비행기 창가에서 출발해 부산외대에 도착하고, 도서관에서 유학 정보를 찾아보세요.',
    land: '유학생활 시작', campusDestination: '남산캠퍼스행', findGuide: '유학 정보 바로 찾기', journeyRoute: '여정 구간', flightMotion: '창밖 풍경 멈춤', flightResume: '창밖 풍경 재생',
    flightStop: '비행 중', touchdownStop: '착륙 중', landSkip: '캠퍼스로 바로 이동', campusStop: '부산외대', libraryStop: '도서관',
    arrivalTitle: '부산외대에 도착했어요', arrivalIntro: '남산캠퍼스를 둘러보고, 도서관에서 첫 학기에 필요한 정보를 찾아보세요.',
    enterLibrary: '도서관으로 가기', libraryTitle: '유학 안내 도서관', libraryIntro: '책을 골라 단계별 안내를 보거나 궁금한 내용을 바로 검색하세요.',
    libraryReference: '부산외대 중앙도서관 시설 안내 ↗', journeyVisualCredit: '기내와 활주로는 연출 이미지이며, 3D 도서관은 부산외대 중앙도서관 시설 사진을 참고해 만들었습니다.',
    bookSelection: '안내 책 선택', beforeTitle: '출발 준비', beforeTopics: '비자 · 주거 · 보증인', firstTitle: '첫 학기', firstTopics: '시간표 · 대사관 · 장학금', lifeTitle: '부산 생활', lifeTopics: '맛집 · 나들이 · 축제 · 알바',
    study: '국립국제교육원 Study in Korea', mofa: '외교부', busan: '부산광역시', visit: '비짓부산',
  },
  ja: {
    journeyTitle: '釜山外大への旅', journeyIntro: '飛行機で出発し、釜山外国語大学へ。図書館で留学に必要な情報を探しましょう。',
    land: '留学生活を始める', campusDestination: '南山キャンパス行き', findGuide: '留学情報へ進む', journeyRoute: '旅のルート', flightMotion: '窓の景色を止める', flightResume: '窓の景色を再生',
    flightStop: '飛行中', touchdownStop: '着陸中', landSkip: '大学へ直接進む', campusStop: '大学', libraryStop: '図書館',
    arrivalTitle: '釜山外大に到着しました', arrivalIntro: '南山キャンパスを見て、図書館で最初の学期に必要な情報を探しましょう。',
    enterLibrary: '図書館へ行く', libraryTitle: '留学ガイド図書館', libraryIntro: '本を選んで留学の段階ごとに調べるか、気になることを検索できます。',
    libraryReference: '釜山外国語大学の中央図書館案内 ↗', journeyVisualCredit: '機内と滑走路はイメージです。3D図書館は釜山外国語大学の中央図書館の施設写真を参考に制作しました。',
    bookSelection: 'ガイドの本を選ぶ', beforeTitle: '出発準備', beforeTopics: 'ビザ・住まい・保証人', firstTitle: '最初の学期', firstTopics: '時間割・大使館・奨学金', lifeTitle: '釜山での生活', lifeTopics: 'グルメ・観光・祭り・アルバイト',
    study: '国立国際教育院 Study in Korea', mofa: '韓国外務省', busan: '釜山広域市', visit: 'Visit Busan',
  },
  en: {
    journeyTitle: 'Your journey to BUFS', journeyIntro: 'Start by the airplane window, land at BUFS, and find the information you need in the library.',
    land: 'Start my study abroad journey', campusDestination: 'To Namsan Campus', findGuide: 'Go straight to the guide', journeyRoute: 'Journey stages', flightMotion: 'Pause window view', flightResume: 'Play window view',
    flightStop: 'In flight', touchdownStop: 'Landing', landSkip: 'Skip to campus', campusStop: 'Campus', libraryStop: 'Library',
    arrivalTitle: 'Welcome to BUFS', arrivalIntro: 'Look around Namsan Campus, then head to the library for your first-semester essentials.',
    enterLibrary: 'Go to the library', libraryTitle: 'Study Abroad Library', libraryIntro: 'Pick a book for your stage of the journey, or search across all guides.',
    libraryReference: 'BUFS Central Library facilities ↗', journeyVisualCredit: 'The cabin and runway are illustrative scenes. The 3D library was inspired by photographs of the BUFS Central Library.',
    bookSelection: 'Choose a guidebook', beforeTitle: 'Before you go', beforeTopics: 'Visas, housing, guarantors', firstTitle: 'First semester', firstTopics: 'Timetables, embassies, funding', lifeTitle: 'Life in Busan', lifeTopics: 'Food, outings, festivals, work',
    study: 'Study in Korea · NIIED', mofa: 'Ministry of Foreign Affairs', busan: 'Busan Metropolitan City', visit: 'Visit Busan',
  },
};

const arrivalCopy = {
  ko: {
    arrivalStop: '입국 준비', terminalTitle: '한국에 도착했어요', terminalIntro: '한국에서의 첫날, 준비한 서류와 머물 곳을 확인하고 부산외대로 향하세요.', toCampus: '부산외대로 이동',
    paperTitle: '유학생 입국 준비표', paperNote: '안내용 체크리스트입니다. 이 페이지에서 개인정보를 입력하거나 서류를 제출할 필요는 없어요.',
    paperVisa: '여권과 유학 비자', paperVisaHelp: '여권과 입학 관련 서류를 챙기고, 본인의 비자와 준비물을 공식 안내에서 확인하세요.', paperVisaLink: '유학 비자 안내',
    paperDeclaration: '전자입국신고 대상 확인', paperDeclarationHelp: '본인이 신고 대상인지, 언제 제출하는지 공식 전자입국신고서 안내에서 확인하세요.', paperDeclarationLink: '전자입국신고서 공식 안내 ↗',
    paperAddress: '한국에서 머물 주소와 학교 연락처', paperAddressHelp: '숙소 주소와 부산외대 국제교류처 연락처를 휴대폰에서 바로 열 수 있게 준비하세요.', paperAddressLink: '부산외대 국제교류처 연락처 ↗',
    paperDone: '준비 확인', progress: (checked, total) => `${total}개 중 ${checked}개 확인`, guideResults: '유학 안내 결과',
    landSkip: '입국 준비로 바로 이동', campusDesk: '첫 학기 바로가기',
    deskClasses: '수업 시작하기', deskClassesHelp: '학생포털에서 시간표를 찾고, E-Class에서 과제와 수업을 확인하세요.', deskClassesLink: '시간표·출결 안내',
    deskLife: '학교생활 정보', deskLifeHelp: '유학생이 참여할 수 있는 프로그램과 학교 공지를 확인하세요.', deskLifeLink: '유학생 공지 안내',
    deskFunding: '장학금과 지원', deskFundingHelp: '입학 장학 안내와 재학 중 지원 공지를 나눠 확인하세요.', deskFundingLink: '장학·생활 지원 안내',
    videosTitle: '캠퍼스 영상', videosTopics: '항공 영상 · 버스 안내', storiesTopics: '세 학생의 인터뷰', returnBooks: '책 덮고 책장으로',
    journeyVisualCredit: '기내·활주로·공항문은 3D로 연출했습니다. 도서관은 부산외대 중앙도서관 사진을 참고했습니다.',
  },
  ja: {
    arrivalStop: '入国準備', terminalTitle: '韓国に到着しました', terminalIntro: '韓国での最初の日に、必要な書類と滞在先を確認してから釜山外国語大学へ向かいましょう。', toCampus: '釜山外大へ進む',
    paperTitle: '留学生の入国準備チェック', paperNote: '入国準備のためのチェックリストです。このページで個人情報の入力や書類の提出は必要ありません。',
    paperVisa: 'パスポートと留学ビザ', paperVisaHelp: 'パスポートと入学関係書類を準備し、ご自身のビザと必要書類を公式案内で確認してください。', paperVisaLink: '留学ビザ案内',
    paperDeclaration: '電子入国申告の対象を確認', paperDeclarationHelp: '申告が必要か、いつ提出するかは公式の電子入国申告案内で確認してください。', paperDeclarationLink: '電子入国申告の公式案内 ↗',
    paperAddress: '韓国の滞在先と大学の連絡先', paperAddressHelp: '滞在先の住所と釜山外大の国際交流処の連絡先をすぐ確認できるようにしておきましょう。', paperAddressLink: '国際交流処の連絡先 ↗',
    paperDone: '準備確認', progress: (checked, total) => `${total}項目中${checked}項目確認済み`, guideResults: '留学ガイドの結果',
    landSkip: '入国準備へ直接進む', campusDesk: '最初の学期の案内',
    deskClasses: '授業の準備', deskClassesHelp: '学生ポータルで時間割を、E-Classで授業や課題を確認できます。', deskClassesLink: '時間割・出席案内',
    deskLife: '大学生活の情報', deskLifeHelp: '留学生が参加できるプログラムと大学のお知らせを確認しましょう。', deskLifeLink: '留学生向けのお知らせ',
    deskFunding: '奨学金と支援', deskFundingHelp: '入学時の奨学金と、入学後に利用できる支援を分けて確認できます。', deskFundingLink: '奨学金・生活支援',
    videosTitle: 'キャンパス映像', videosTopics: '空撮・バス案内', storiesTopics: '学生3名のインタビュー', returnBooks: '本を閉じて本棚へ',
    journeyVisualCredit: '機内・滑走路・空港の入口は3Dで制作しました。図書館は釜山外国語大学の中央図書館の写真を参考にしています。',
  },
  en: {
    arrivalStop: 'Arrival', terminalTitle: 'You’ve arrived in Korea', terminalIntro: 'Check your documents and accommodation details before heading to BUFS.', toCampus: 'Continue to BUFS',
    paperTitle: 'International student arrival checklist', paperNote: 'Use this page as a checklist. It does not ask for personal details or submit documents.',
    paperVisa: 'Passport and student visa', paperVisaHelp: 'Keep your passport and admission documents handy, and check the official guidance for your visa and documents.', paperVisaLink: 'Student visa guide',
    paperDeclaration: 'Check whether you need to declare your arrival', paperDeclarationHelp: 'Use the official e-Arrival Card site to check whether you need to file a declaration and when to do it.', paperDeclarationLink: 'Official e-Arrival Card guidance ↗',
    paperAddress: 'Your address in Korea and BUFS contacts', paperAddressHelp: 'Keep your accommodation address and BUFS international office contact details handy on your phone.', paperAddressLink: 'Contact the BUFS international office ↗',
    paperDone: 'CHECKED', progress: (checked, total) => `${checked} of ${total} checked`, guideResults: 'Study abroad guide results',
    landSkip: 'Skip to arrival', campusDesk: 'First-semester essentials',
    deskClasses: 'Get ready for class', deskClassesHelp: 'Find your timetable in the student portal, then use E-Class for lessons and assignments.', deskClassesLink: 'Timetable and attendance',
    deskLife: 'Campus life', deskLifeHelp: 'Find announcements and programs open to international students.', deskLifeLink: 'International student notices',
    deskFunding: 'Scholarships and support', deskFundingHelp: 'Find admission scholarships and check what support is open to current students.', deskFundingLink: 'Scholarships and living support',
    videosTitle: 'Campus videos', videosTopics: 'Aerial tour and bus guide', storiesTopics: 'Three student interviews', returnBooks: 'Close the book',
    journeyVisualCredit: 'The cabin, runway, and terminal entrance are 3D scenes. The library was inspired by photographs of the BUFS Central Library.',
  },
};

Object.assign(copy.ko, {
  tour: '캠퍼스 둘러보기', visit: '처음 방문하신다면', busIllustration: '예시 이미지',
  campusPhoto: '오후의 남산캠퍼스 광장', campusMorning: '아침 금정산 아래 남산캠퍼스 전경',
  photoControls: '캠퍼스 사진 선택', afternoon: '오후 광장', morning: '아침 전경',
  pausePhotos: '자동 전환 멈춤', playPhotos: '자동 전환 시작',
  credits: '사진과 로고 출처', overviewCredit: '전경 사진 · 부산외국어대학교 (2013)',
  plazaCredit: '교내 사진 · Donggeon (2015)', logoCredit: '로고 · 부산외국어대학교 공식 홈페이지',
  cropCredit: '사진은 원본을 사용했으며 화면 크기에 따라 일부가 잘려 보일 수 있습니다.',
  busGuide: '마을버스 금정구3번은 부산외대에서 남산역까지 갔다가 돌아오는 순환 노선이에요. 범어사역 3번출구나 남산역 3번출구에서 타세요.', busTimesTitle: '금정구3번 한눈에 보기', busFirstLabel: '첫차', busLastLabel: '막차', busGapLabel: '배차간격', busGapValue: '약 10분', busStopsLabel: '정류장', busStops: '부산외대건학관 → 부산외대 정문 → 외성생활관 → 범어사역 3번출구 → 남산역 3번출구(회차) → 금산빌라 → 부산외대 정문 → 부산외대건학관', busSource: '카카오맵(부산시 제공 정보), 2026년 12월 14일 확인. 시간은 바뀔 수 있으니 타기 전에 실시간 도착 정보를 확인하세요.',
  mapGuide: '오른쪽 위 지도의 핀이 영상에 보이는 구역으로 이동합니다.',
  zoneCredit: '영상 구역 분류 · 부산외대 공식 캠퍼스 지도',
  mapCredit: '영상 위치 지도 · © OpenStreetMap 기여자 (ODbL)', terrainPhotoCredit: '비행 장면 지표 사진 · EOxCloudless, EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2021)', terrainHeightCredit: '비행 장면 지형 고도 · Terrain Tiles on AWS (Mapzen; SRTM·NASADEM 등)', buildingCredit: '비행 장면 건물 · © OpenStreetMap 기여자 (ODbL)',
  campusGroup: '학교와 유학', lifeGroup: '생활과 금정구',
  videoError: '영상을 불러오지 못했습니다. 아래 안내 링크를 이용해 주세요.',
  allInterviews: '전체 인터뷰 보기',
  backToStories: '메인으로 돌아가기',
  interviewPeople: '인터뷰이 바로가기',
  pendingAnswer: '[답변 추가 확인 필요]',
  exploreIntro: '입학 준비부터 금정구 나들이까지, 필요한 공식 안내를 찾아보세요.',
  bufs: '부산외대 국제교류처', district: '금정구청', newTab: '새 탭에서 열림',
});
Object.assign(copy.ja, {
  tour: 'キャンパスを見る', visit: '初めて訪れる方へ', busIllustration: 'イメージ画像',
  campusPhoto: '午後の南山キャンパスの広場', campusMorning: '朝の金井山と南山キャンパスの全景',
  photoControls: 'キャンパス写真の選択', afternoon: '午後の広場', morning: '朝の全景',
  pausePhotos: '自動切り替えを停止', playPhotos: '自動切り替えを開始',
  credits: '写真・ロゴの出典', overviewCredit: '全景写真 · 釜山外国語大学（2013年）',
  plazaCredit: 'キャンパス内の写真 · Donggeon（2015年）', logoCredit: 'ロゴ · 釜山外国語大学公式サイト',
  cropCredit: '写真は原本を使用しています。画面サイズによっては一部が切れて表示されます。',
  busGuide: 'マウルバス「金井区3」は釜山外大から南山駅まで行って戻る循環路線です。梵魚寺駅3番出口か南山駅3番出口から乗れます。', busTimesTitle: '金井区3番バスの概要', busFirstLabel: '始発', busLastLabel: '終発', busGapLabel: '運行間隔', busGapValue: '約10分', busStopsLabel: '停留所', busStops: '釜山外大建学館 → 釜山外大正門 → 外成生活館 → 梵魚寺駅3番出口 → 南山駅3番出口（折り返し） → 錦山ヴィラ → 釜山外大正門 → 釜山外大建学館', busSource: 'カカオマップ（釜山市提供情報）、2026年12月14日確認。時刻は変わることがあるため、乗る前にリアルタイムの到着情報を確認してください。',
  mapGuide: '右上の地図のピンが、映像に映るエリアへ移動します。',
  zoneCredit: '動画のエリア区分 · 釜山外国語大学公式キャンパスマップ',
  mapCredit: '動画内の位置地図 · © OpenStreetMap contributors (ODbL)', terrainPhotoCredit: '飛行シーンの地表写真 · EOxCloudless、EOX IT Services GmbH（Contains modified Copernicus Sentinel data 2021）', terrainHeightCredit: '飛行シーンの標高 · Terrain Tiles on AWS（Mapzen、SRTM・NASADEM など）', buildingCredit: '飛行シーンの建物 · © OpenStreetMap contributors (ODbL)',
  campusGroup: '大学と留学', lifeGroup: '暮らしと金井区',
  videoError: '動画を読み込めませんでした。下の案内リンクをご利用ください。',
  allInterviews: 'インタビュー全文を読む',
  backToStories: 'トップページに戻る',
  interviewPeople: 'インタビューを選ぶ',
  pendingAnswer: '[回答の確認が必要です]',
  exploreIntro: '入学準備から金井区のお出かけまで、必要な公式情報を探せます。',
  bufs: '釜山外国語大学 国際交流処', district: '金井区庁', newTab: '新しいタブで開きます',
});

function setupVideos(initialLanguage) {
  const languageUpdates = [];
  for (const [key, config] of Object.entries(siteContent.videos)) {
    if (!config.src) continue;
    const card = document.querySelector(`[data-media="${key}"]`);
    if (!card) continue;
    const frame = card.querySelector('.media-frame');
    const archive = card.closest('#watch');
    const status = frame.querySelector('.media-status');
    const video = document.createElement('video');
    const title = card.querySelector('h2');
    title.id = `video-${key}`;
    video.setAttribute('aria-labelledby', title.id);
    video.controls = true;
    video.playsInline = true;
    if (config.autoplay) {
      video.defaultMuted = true;
      video.muted = true;
    }
    video.preload = archive ? 'none' : 'metadata';
    frame.querySelector('.illustrative')?.remove();
    status.hidden = true;
    status.setAttribute('role', 'status');
    for (const [lang, src] of Object.entries(config.captions)) {
      if (!src) continue;
      const track = document.createElement('track');
      track.kind = 'captions';
      track.srclang = lang;
      track.label = { ko: '한국어', ja: '日本語', en: 'English' }[lang];
      track.src = src;
      video.append(track);
    }
    video.addEventListener('error', () => {
      status.dataset.t = 'videoError';
      status.textContent = copy[document.documentElement.lang].videoError;
      status.hidden = false;
    });
    frame.prepend(video);
    const sourceFor = lang => config.localizedSources?.[lang] || config.src;
    video.src = sourceFor(initialLanguage);
    function playOnOpen() {
      if (archive?.hidden || card.hidden) {
        video.pause();
      } else if (config.autoplay) {
        video.play().catch(() => { /* Native controls are available if blocked. */ });
      }
    }
    document.addEventListener('journeyarchivechange', playOnOpen);
    playOnOpen();

    if (config.localizedSources) {
      let pendingPlayback;
      let sourceChange;
      languageUpdates.push(lang => {
        const nextSource = new URL(sourceFor(lang), document.baseURI).href;
        if (video.src === nextSource) return;
        pendingPlayback ??= { time: video.currentTime, playing: !video.paused && !video.ended, rate: video.playbackRate };
        sourceChange?.abort();
        sourceChange = new AbortController();
        status.hidden = true;
        video.addEventListener('loadedmetadata', () => {
          const { time, playing, rate } = pendingPlayback;
          pendingPlayback = undefined;
          video.currentTime = Math.min(time, video.duration);
          video.playbackRate = rate;
          if (playing && !archive?.hidden && !card.hidden) video.play().catch(() => { /* Native controls are available if blocked. */ });
        }, { once: true, signal: sourceChange.signal });
        video.src = nextSource;
      });
    }
  }
  return languageUpdates;
}

function renderInterviews(lang) {
  const container = document.querySelector('#interviews');
  const people = document.querySelector('#interview-people');
  const interviews = siteContent.interviews.filter(item => item[lang]?.answers.length);
  container.querySelector('.story-empty').hidden = interviews.length > 0;
  container.querySelectorAll('article').forEach(article => article.remove());
  if (people) {
    people.replaceChildren();
    people.hidden = interviews.length === 0;
  }
  for (const [index, interview] of interviews.entries()) {
    const { country, preview, answers, name = interview.name } = interview[lang];
    const article = document.createElement('article');
    const identity = document.createElement('div');
    const person = document.createElement('div');
    const heading = document.createElement(people ? 'h2' : 'h3');
    const countryLabel = document.createElement('p');
    const excerpt = document.createElement('p');
    heading.textContent = name;
    countryLabel.textContent = country;
    countryLabel.className = 'story-country';
    excerpt.className = 'story-preview';
    excerpt.textContent = preview;
    identity.className = 'story-identity';
    person.append(heading, countryLabel);
    identity.append(person);
    if (interview.flag) {
      const flag = document.createElement('span');
      flag.className = `story-flag flag-${interview.flag}`;
      flag.setAttribute('aria-hidden', 'true');
      identity.append(flag);
    }
    article.append(identity, excerpt);
    container.append(article);

    const interviewId = `interview-${index + 1}`;
    if (!people) {
      const link = document.createElement('a');
      const arrow = document.createElement('span');
      link.className = 'story-link story-card-link';
      link.href = `interviews.html${lang === 'ko' ? '' : `?lang=${lang}`}#${interviewId}`;
      link.textContent = copy[lang].allInterviews;
      link.setAttribute('aria-label', `${copy[lang].allInterviews} · ${name}`);
      arrow.textContent = '→';
      arrow.setAttribute('aria-hidden', 'true');
      link.append(arrow);
      article.append(link);
      continue;
    }

    heading.id = interviewId;
    heading.tabIndex = -1;
    const jump = document.createElement('a');
    jump.href = `#${interviewId}`;
    jump.textContent = name;
    people.append(jump);
    const transcript = document.createElement('dl');
    siteContent.interviewQuestions[lang].forEach((question, index) => {
      const term = document.createElement('dt');
      const answer = document.createElement('dd');
      term.textContent = question;
      if (answers[index] === null) {
        const pending = document.createElement('em');
        pending.textContent = copy[lang].pendingAnswer;
        answer.append(pending);
      } else {
        answer.textContent = answers[index];
      }
      transcript.append(term, answer);
    });
    article.append(transcript);
  }
}

const flowCopy = {
  ko: {
    flightStep: '비행', prepareStep: '출국 준비', flightIntroText: '창가에서 바라본 부산. 스크롤을 내리며 활주로까지 함께 가요.',
    scrollToRunway: '아래로 내려 착륙 보기', runwayTitle: '부산의 활주로에 닿았어요', prepareCta: '출국준비를 해요',
    prepareTitle: '한국으로 떠나기 전에', prepareIntro: '서류철에서 필요한 항목을 골라 출국 전 확인할 내용을 살펴보세요.',
    passportSet: '유학생 출국 준비 안내서', pauseFlight: '창가 움직임 멈추기', playFlight: '창가 움직임 재생',
    prepareContents: '출국 준비 서류 목차', bookContents: '책 목차', startStudent: '유학생활 시작',
    shelfIntro: '책장에서 원하는 주제를 골라 펼쳐 보세요. 책의 목차에서 필요한 정보로 바로 이동할 수 있어요.',
    bookAcademics: '학교생활', bookAcademicsNote: '시간표 · 도서관 · 행사', bookSupport: '유학생 지원', bookSupportNote: '장학금 · 등록 · 생활 지원',
    previousPage: '이전 페이지', nextPage: '다음 페이지', pagePosition: (page, count) => count + '쪽 중 ' + page + '쪽',
    immigration: '법무부 전자입국신고서', moreHelp: '부산외대 국제교류처에 문의', whatToCheck: '확인할 사항',
  },
  ja: {
    flightStep: 'フライト', prepareStep: '出国準備', flightIntroText: '窓の外に釜山が見えてきました。スクロールして着陸までの景色を眺めましょう。',
    scrollToRunway: '下へ進んで着陸を見る', runwayTitle: '釜山に着陸しました', prepareCta: '出国準備をする',
    prepareTitle: '韓国へ出発する前に', prepareIntro: '書類の目次から、出発前に確認したい項目を選んでください。',
    passportSet: '留学生の渡航準備ガイド', pauseFlight: '窓辺の動きを止める', playFlight: '窓辺の動きを再開する',
    prepareContents: '出国準備の目次', bookContents: '本の目次', startStudent: '留学生活を始める',
    shelfIntro: '本棚から気になる本を開きましょう。本の目次から読みたい項目へ進めます。',
    bookAcademics: '大学生活', bookAcademicsNote: '時間割・図書館・行事', bookSupport: '留学生支援', bookSupportNote: '奨学金・登録・生活支援',
    previousPage: '前のページ', nextPage: '次のページ', pagePosition: (page, count) => count + 'ページ中' + page + 'ページ',
    immigration: '韓国法務部 電子入国申告', moreHelp: '釜山外国語大学の国際交流処に問い合わせる', whatToCheck: '確認すること',
  },
  en: {
    flightStep: 'Flight', prepareStep: 'Departure prep', flightIntroText: 'Busan comes into view. Scroll down to follow the flight to the runway.',
    scrollToRunway: 'Scroll to see the landing', runwayTitle: 'We’ve landed in Busan', prepareCta: 'Get ready to depart',
    prepareTitle: 'Before you leave for Korea', prepareIntro: 'Open your departure folder to check what to prepare, one topic at a time.',
    passportSet: 'International student departure guide', pauseFlight: 'Pause window motion', playFlight: 'Resume window motion',
    prepareContents: 'Departure folder contents', bookContents: 'Book contents', startStudent: 'Start student life',
    shelfIntro: 'Pick a book from the shelf and open its contents to find the information you need.',
    bookAcademics: 'Campus life', bookAcademicsNote: 'Timetables, library, events', bookSupport: 'Student support', bookSupportNote: 'Funding and registration',
    previousPage: 'Previous page', nextPage: 'Next page', pagePosition: (page, count) => 'Page ' + page + ' of ' + count,
    immigration: 'Ministry of Justice e-Arrival Card', moreHelp: 'Contact the BUFS international office', whatToCheck: 'What to check',
  },
};

const departureNotes = {
  admission: [
    ['지원하려는 학기와 신입학·편입학 구분부터 확인하세요.', '제출 방식, 번역·인증 요구, 접수 마감은 모집요강에서 확인하세요.'],
    ['入学時期と新入学・編入学の区分を確認します。', '提出方法、翻訳・認証の要件、締切は募集要項で確認してください。'],
    ['Confirm the intake and whether you are applying for freshman or transfer admission.', 'Check document submission, translation and authentication rules, and deadlines in the admissions guide.'],
  ],
  visa: [
    ['입학허가서와 과정에 맞는 비자 종류를 확인하세요.', '신청할 공관의 서류 목록과 방문 예약 절차를 확인하세요.'],
    ['入学許可書と課程に合ったビザの種類を確認します。', '申請先の公館で、必要書類と訪問予約の手順を確認してください。'],
    ['Check your admission letter and the visa type for your program.', 'Confirm the documents and appointment process with the mission handling your application.'],
  ],
  housing: [
    ['입사 신청 기간, 입실 날짜, 방 배정 안내를 확인하세요.', '입실 전날 도착한다면 그날 머물 곳도 따로 정해 두세요.'],
    ['申込期間、入寮日、部屋の割り当てを確認します。', '入寮日より前に到着する場合は、その日の宿泊先も手配しましょう。'],
    ['Check the application window, move-in date, and room assignment details.', 'Arrange somewhere to stay if you arrive before move-in.'],
  ],
  rent: [
    ['월세 외에 관리비와 공과금이 어떻게 청구되는지 물어보세요.', '보증금 반환 시점과 중도 해지 조건도 계약서에서 확인하세요.'],
    ['家賃のほかに、管理費と光熱費の請求方法を確認します。', '保証金の返還時期と途中解約の条件も契約書で確認してください。'],
    ['Ask how maintenance charges and utilities are billed.', 'Read the deposit return and early termination terms in the lease.'],
  ],
  guarantor: [
    ['보증 범위와 기간, 보증인이 부담할 수 있는 금액을 확인하세요.', '이해하기 어려운 조항은 서명 전에 상담을 받아 보세요.'],
    ['保証の範囲・期間と保証人が負担し得る金額を確認します。', 'わかりにくい条項があれば、署名前に相談しましょう。'],
    ['Ask how much the guarantor would cover, for what, and for how long.', 'Get help with any terms you cannot confidently explain before signing.'],
  ],
  packing: [
    ['서류 원본을 손에 닿는 곳에 두고 사본을 따로 보관하세요.', '공항에서 숙소까지 갈 방법과 늦게 도착할 때 연락할 곳을 저장해 두세요.'],
    ['書類の原本は取り出しやすい場所に、コピーは別に保管しましょう。', '空港から宿泊先への行き方と、到着が遅れたときの連絡先を保存します。'],
    ['Keep originals close at hand and store copies separately.', 'Save directions from the airport and a contact to call if you arrive late.'],
  ],
  'arrival-card': [
    ['여권이나 체류 상태에 따라 신고 대상이 달라질 수 있어요.', '공식 사이트에서 본인에게 맞는 항목을 확인한 뒤 진행하세요.'],
    ['パスポートや在留状況によって申告の要否が異なります。', '公式サイトで自分に当てはまる案内を確認してから手続きしてください。'],
    ['The requirement can depend on your passport or residence status.', 'Check the official site for the guidance that applies to you before filing.'],
  ],
  insurance: [
    ['한국 입국일부터 보험 보장이 시작되는 날짜까지의 기간을 확인하세요.', '기존에 든 보험이 있다면 한국에서 이용 가능한 의료기관과 청구 방법을 물어보세요.'],
    ['入国日から補償が始まる日までの期間を確認します。', '既に保険がある場合は、韓国で利用できる医療機関と請求方法を確認しましょう。'],
    ['Check for a gap between arrival and the start of coverage.', 'If you already have insurance, ask which providers you can use in Korea and how to submit a claim.'],
  ],
};

function normalizeGuideQuery(value) {
  return value.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
}

function setupJourney() {
  const intro = document.querySelector('#top[data-scene]');
  if (!intro) return () => {};
  history.scrollRestoration = 'manual';

  const scenes = [...document.querySelectorAll('[data-scene]')];
  const stage = intro.querySelector('.flight-stage');
  const finale = intro.querySelector('.flight-final');
  const cue = intro.querySelector('.flight-cue');
  const jumpLink = document.querySelector('#scroll-to-runway');
  const driftToggle = document.querySelector('#flight-drift-toggle');
  const main = document.querySelector('#main');
  const doors = document.querySelector('#terminal-doors');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const search = document.querySelector('#guide-search');
  const results = document.querySelector('#guide-matches');
  const searchStatus = document.querySelector('#guide-status');
  const cards = new Map(siteContent.guide.map(item => [item.id, item]));
  const media = document.querySelector('#watch');
  const mediaCards = [...media.querySelectorAll('[data-media]')];
  const bookReader = document.querySelector('#book-reader');
  const bookHeading = document.querySelector('#book-title');
  const libraryStack = document.querySelector('.library-stack');
  const libraryCanvas = document.querySelector('#library-scene');
  const books = [...document.querySelectorAll('[data-journey-book]')];
  const prepIds = ['admission', 'visa', 'housing', 'rent', 'guarantor', 'packing', 'arrival-card', 'insurance'];
  const bookIds = {
    academics: ['timetable', 'library', 'events'],
    support: ['funding', 'notices', 'registration', 'embassy', 'insurance'],
    life: ['food', 'outing', 'busan-spots', 'festival', 'busan-festivals', 'work'],
    videos: ['campus', 'bus'],
    interviews: siteContent.interviews.map((_, index) => 'interview-' + (index + 1)),
  };
  const aliases = {
    arrival: 'prepare', school: 'book-academics', support: 'book-support', life: 'book-life',
    watch: 'book-videos/campus', stories: 'book-interviews', 'guide-info': 'explore',
  };
  let lang = 'ko';
  let frame = 0;
  let autoLandingFrame = 0;
  let current = {};
  let renderedUrl;
  let revealBook;
  let finishShelfReveal;
  let leafAnimation;
  let doorTimer;
  let doorFinish;
  let sceneTransition;
  let folderAnimation;
  let arrived = false;

  const koreaHour = new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Seoul', hour: '2-digit', hourCycle: 'h23' });
  function updateFlightLight() {
    const hour = Number(koreaHour.format(Date.now()));
    const light = hour < 6 || hour >= 19 ? 'night' : hour < 12 ? 'day' : 'afternoon';
    if (document.documentElement.dataset.flightLight !== light) document.documentElement.dataset.flightLight = light;
  }
  updateFlightLight();
  setInterval(updateFlightLight, 30_000);
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) updateFlightLight();
  });

  function strings() {
    return { ...copy[lang], ...guideCopy[lang], ...journeyCopy[lang], ...flowCopy[lang] };
  }

  function element(tag, value, className) {
    const node = document.createElement(tag);
    node.textContent = value;
    if (className) node.className = className;
    return node;
  }

  function link(text, route, className) {
    const node = element('a', text, className);
    node.href = '#' + route;
    node.dataset.journeyLink = '';
    return node;
  }

  function sourceLink(text, href) {
    const node = element('a', text, 'reading-source-link');
    node.href = href;
    node.target = '_blank';
    node.rel = 'noopener noreferrer';
    return node;
  }

  function routeState() {
    const hash = location.hash.slice(1);
    const route = Object.hasOwn(aliases, hash) ? aliases[hash] : hash;
    if (route === 'prepare' || route.startsWith('prepare/')) {
      const item = route.split('/')[1];
      return { scene: 'prepare', item: prepIds.includes(item) ? item : prepIds[0] };
    }
    if (route.startsWith('book-')) {
      const [book, item] = route.slice(5).split('/');
      if (Object.hasOwn(bookIds, book)) {
        const all = bookIds[book];
        return { scene: 'explore', book, item: all.includes(item) ? item : all[0] };
      }
    }
    return { scene: route === 'explore' ? 'explore' : 'top' };
  }

  function drawFlight(immediate = false) {
    frame = 0;
    if (intro.hidden) return;
    const distance = intro.offsetHeight - stage.offsetHeight;
    const progress = reduced.matches || distance <= 0
      ? 1 : Math.min(1, Math.max(0, -intro.getBoundingClientRect().top / distance));
    function ramp(from, to) {
      const t = Math.min(1, Math.max(0, (progress - from) / (to - from)));
      return t * t * (3 - 2 * t);
    }
    intro.style.setProperty('--flight-copy', reduced.matches ? 1 : 1 - ramp(.23, .63));
    intro.style.setProperty('--flight-cue', 1 - ramp(.54, .82));
    const landed = progress >= .985;
    intro.toggleAttribute('data-landed', landed);
    const relocateFocus = landed && cue.contains(document.activeElement);
    finale.hidden = !landed;
    cue.hidden = landed;
    driftToggle.hidden = reduced.matches || progress >= .24;
    if (relocateFocus) finale.querySelector('a').focus({ preventScroll: true });
    else if (driftToggle.hidden && document.activeElement === driftToggle) jumpLink.focus({ preventScroll: true });
    const depth = { progress, immediate };
    intro.flightDepth = depth;
    intro.dispatchEvent(new CustomEvent('flightdepth', { detail: depth }));
  }

  function requestFlight() {
    if (reduced.matches) return;
    if (!intro.hidden && !frame) frame = requestAnimationFrame(() => drawFlight(Boolean(autoLandingFrame)));
  }

  function stopLandingPlayback() {
    if (!autoLandingFrame) return;
    cancelAnimationFrame(autoLandingFrame);
    autoLandingFrame = 0;
  }

  function jumpToLanding(focus, animate = false) {
    stopLandingPlayback();
    const top = intro.getBoundingClientRect().top + window.scrollY + intro.offsetHeight - stage.offsetHeight;
    if (animate && !reduced.matches) {
      const start = window.scrollY;
      const elapsedFrom = performance.now();
      const fraction = (top - start) / Math.max(intro.offsetHeight - stage.offsetHeight,1);
      const duration = 3650 * Math.min(1, Math.max(.24, fraction));
      function play(now) {
        const time = Math.min((now - elapsedFrom) / duration,1);
        const progress = time * time * (3 - 2 * time);
        window.scrollTo({ top: start + (top - start) * progress, behavior: 'instant' });
        if (time < 1 && !intro.hidden) {
          autoLandingFrame = requestAnimationFrame(play);
        } else {
          autoLandingFrame = 0;
          drawFlight(true);
          if (focus && document.activeElement === jumpLink) finale.querySelector('a').focus({ preventScroll: true });
        }
      }
      autoLandingFrame = requestAnimationFrame(play);
      return;
    }
    window.scrollTo({ top, behavior: 'instant' });
    drawFlight(true);
    if (reduced.matches) finale.scrollIntoView({ block: 'start', behavior: 'instant' });
    if (focus && !finale.hidden) finale.querySelector('a').focus({ preventScroll: true });
  }

  jumpLink.addEventListener('click', event => {
    event.preventDefault();
    jumpToLanding(true, true);
  });
  driftToggle.addEventListener('click', () => {
    const paused = intro.toggleAttribute('data-window-paused');
    driftToggle.dataset.t = paused ? 'playFlight' : 'pauseFlight';
    driftToggle.textContent = strings()[driftToggle.dataset.t];
  });
  window.addEventListener('scroll', requestFlight, { passive: true });
  window.addEventListener('resize', requestFlight);
  window.addEventListener('wheel', stopLandingPlayback, { passive: true });
  window.addEventListener('touchstart', stopLandingPlayback, { passive: true });
  window.addEventListener('keydown', event => {
    if (['Escape','ArrowUp','ArrowDown','PageUp','PageDown','Home','End',' '].includes(event.key)) stopLandingPlayback();
  });
  const header = document.querySelector('.site-header');
  new ResizeObserver(() => {
    intro.style.setProperty('--flight-header-gap', (header.offsetHeight + 12) + 'px');
  }).observe(header);
  reduced.addEventListener('change', () => {
    if (reduced.matches) {
      stopLandingPlayback();
      const enteringPrepare = !doors.hidden && location.hash === '#prepare';
      closeDoors();
      sceneTransition?.skipTransition();
      folderAnimation?.cancel();
      leafAnimation?.cancel();
      if (enteringPrepare) render(true);
    }
    drawFlight();
  });

  function turnPaper(name, backwards = false, opening = false, previousPage = null) {
    leafAnimation?.cancel();
    if (reduced.matches) return;
    const leaf = document.querySelector('#' + name + '-paper .paper-turn');
    if (!leaf.animate) return;
    leaf.toggleAttribute('data-cover', opening);
    leaf.replaceChildren(...(opening && name === 'prepare'
      ? [element('span', strings().passportSet, 'paper-turn-caption')]
      : previousPage ? [previousPage] : []));
    // The sheet lifts off the stack, curls slightly through the turn and settles; its shadow grows while it is in the air.
    const rotation = backwards ? 168 : -168;
    const turn = (share, lift, curl, shadow, opacity = 1, offset) => ({
      opacity, offset, boxShadow: shadow,
      transform: `translateZ(${lift}px) rotateY(${rotation * share}deg) skewY(${-rotation * curl}deg)`,
    });
    leafAnimation = leaf.animate([
      turn(0, 0, 0, '5px 5px 16px #463e2b3d', 1, 0),
      turn(.22, 14, .012, '16px 10px 28px #463e2b4d', 1, .2),
      turn(.55, 22, .018, '24px 14px 36px #463e2b40', 1, .52),
      turn(.86, 8, .006, '10px 6px 20px #463e2b26', .85, .8),
      turn(1, 0, 0, '0 0 0 #463e2b00', 0, 1),
    ], { duration: opening ? 900 : 640, easing: 'cubic-bezier(.4,.06,.2,1)' });
  }

  function captureSheet(selector) {
    const content = document.querySelector(selector);
    if (!content?.childElementCount || reduced.matches) return null;
    const snapshot = content.cloneNode(true);
    snapshot.removeAttribute('id');
    snapshot.querySelectorAll('[id]').forEach(node => node.removeAttribute('id'));
    return snapshot;
  }

  function guideBody(article, entry, prep) {
    const [title, question, answer] = entry[lang];
    const dict = strings();
    article.replaceChildren(element(prep ? 'h2' : 'h3', title, 'paper-title'), element('p', question, 'page-lead'), element('p', answer));
    if (prep) {
      const masthead = element('div', '', 'document-masthead');
      masthead.append(element('span', dict.passportSet), element('span', String(prepIds.indexOf(entry.id) + 1).padStart(2, '0'), 'document-folio'));
      article.prepend(masthead);
    }
    const extra = prep && departureNotes[entry.id]?.[['ko', 'ja', 'en'].indexOf(lang)];
    if (extra) {
      const list = document.createElement('ol');
      list.className = 'document-checklist';
      list.append(...extra.map(note => element('li', note)));
      article.append(element('h3', dict.whatToCheck), list);
    }
    const details = siteContent.libraryDetails?.[entry.id];
    if (details?.[lang]?.length) {
      const facts = document.createElement('dl');
      facts.className = 'book-guide-facts';
      for (const [label, body] of details[lang]) facts.append(element('dt', label), element('dd', body));
      article.append(element('h4', {ko:'공식 안내에서 확인한 내용', ja:'公式案内で確認できた内容', en:'What the official guidance says'}[lang]), facts);
    }
    const official = sourceLink(dict.sourceLink + ' ↗', entry.url);
    const links = element('div', '', 'page-sources');
    links.append(official, element('span', (dict[entry.source] || '') + ' · ' + dict.newTab));
    article.append(links);
    if (details?.links?.length) {
      const list = element('ul', '', 'book-source-links');
      for (const source of details.links) {
        const row = document.createElement('li');
        row.append(sourceLink(source[lang] + ' ↗', source.url));
        list.append(row);
      }
      article.append(list);
    }
  }

  function makeReader(name, ids, currentItem, hrefFor, titleFor) {
    const dict = strings();
    const contents = document.querySelector('#' + name + '-contents');
    const pager = document.querySelector('#' + name + '-pager');
    const index = ids.indexOf(currentItem);
    const list = document.createElement('ol');
    for (const id of ids) {
      const row = document.createElement('li');
      const tab = link(titleFor(id), hrefFor(id));
      if (id === currentItem) tab.setAttribute('aria-current', 'page');
      row.append(tab);
      list.append(row);
    }
    contents.replaceChildren(element('p', dict[name + 'Contents'], 'reading-label'), list);
    const previous = ids[index - 1] ? link(dict.previousPage, hrefFor(ids[index - 1])) : document.createElement('span');
    const next = ids[index + 1] ? link(dict.nextPage, hrefFor(ids[index + 1])) : document.createElement('span');
    pager.replaceChildren(previous, element('span', dict.pagePosition(index + 1, ids.length)), next);
    // Page-edge tabs that stay at mid-height while a long page scrolls; mouse shortcuts for the pager above,
    // so they are left out of the tab order and the accessibility tree.
    const turners = document.querySelector('#' + name + '-turners');
    if (!turners) return;
    const edge = (id, mark, label, side) => {
      if (!id) return element('span', '', 'page-turner ' + side);
      const tab = link(mark, hrefFor(id), 'page-turner ' + side);
      tab.tabIndex = -1;
      tab.title = label + ' · ' + titleFor(id);
      return tab;
    };
    turners.replaceChildren(edge(ids[index - 1], '‹', dict.previousPage, 'back'), edge(ids[index + 1], '›', dict.nextPage, 'onward'));
  }

  function renderInterview(article, id) {
    const index = Number(id.split('-')[1]) - 1;
    const person = siteContent.interviews[index];
    const { country, preview, answers, name = person.name } = person[lang];
    const dict = strings();
    const title = element('h3', name);
    const transcript = document.createElement('dl');
    siteContent.interviewQuestions[lang].forEach((question, index) => {
      transcript.append(element('dt', question), element('dd', answers[index] ?? dict.pendingAnswer));
    });
    article.replaceChildren(title, element('p', country, 'interview-country'), element('p', preview, 'page-lead'), transcript);
  }

  // On a phone the books fold into one sideways row while reading; keep the open one in sight without moving the page.
  function showPressedBook() {
    const pressed = books.find(book => book.getAttribute('aria-pressed') === 'true');
    const row = pressed?.parentElement;
    if (row && row.scrollWidth > row.clientWidth) row.scrollLeft += pressed.getBoundingClientRect().left - row.getBoundingClientRect().left - 8;
  }
  new ResizeObserver(showPressedBook).observe(document.querySelector('.library-shelf'));

  function drawBook(state) {
    const mediaPage = state.book === 'videos' ? state.item : '';
    const oldMedia = mediaCards.find(card => !card.hidden)?.dataset.media;
    media.hidden = !mediaPage;
    mediaCards.forEach(card => { card.hidden = card.dataset.media !== mediaPage; });
    if (oldMedia !== (mediaPage || undefined)) document.dispatchEvent(new Event('journeyarchivechange'));
    bookReader.hidden = !state.book;
    bookReader.dataset.book = state.book || '';
    for (const book of books) book.setAttribute('aria-pressed', String(book.dataset.journeyBook === state.book));
    if (!state.book) return;
    showPressedBook();

    const dict = strings();
    bookHeading.textContent = books.find(book => book.dataset.journeyBook === state.book).querySelector('strong').textContent;
    const items = bookIds[state.book];
    const route = id => 'book-' + state.book + '/' + id;
    const names = { campus: dict.airTitle, bus: dict.busTitle };
    const titleFor = id => {
      if (mediaPage) return names[id];
      if (state.book === 'interviews') {
        const person = siteContent.interviews[Number(id.split('-')[1]) - 1];
        return person[lang].name ?? person.name;
      }
      return cards.get(id)[lang][0];
    };
    makeReader('book', items, state.item, route, titleFor);
    const article = document.querySelector('#book-entry');
    if (mediaPage) {
      article.replaceChildren(element('h3', names[state.item]));
      mediaCards.forEach(card => { card.querySelector('.media-body h2').hidden = true; });
    } else if (state.book === 'interviews') {
      renderInterview(article, state.item);
    } else {
      guideBody(article, cards.get(state.item), false);
    }
  }

  function focusTarget(target, scroll) {
    if (!target) return;
    target.tabIndex = -1;
    target.focus({ preventScroll: true });
    if (scroll) target.scrollIntoView({ block: 'start', behavior: reduced.matches ? 'instant' : 'smooth' });
  }

  // Turning a page keeps the reader where they are, unless the new page's start has gone above the screen:
  // then the view moves just far enough to show that start.
  function keepPlace(start) {
    focusTarget(start, false);
    const top = start?.getBoundingClientRect().top ?? 0;
    if (top < 0) window.scrollBy({ top: top - 16, behavior: reduced.matches ? 'instant' : 'smooth' });
  }

  function render(focus = false, fromShelf = false, fromTerminal = false) {
    renderedUrl = location.href;
    const state = routeState();
    const old = current;
    const sceneChanged = old.scene !== state.scene;
    const pageChanged = sceneChanged || old.book !== state.book || old.item !== state.item;
    current = state;
    // The 3D book is pulled out and opened first; its pages then become the HTML book in the same place.
    // Switching books while one is open keeps the reading strip; the pull-out plays only from the full shelf.
    const pulling = state.book && fromShelf && !old.book && !reduced.matches && !libraryCanvas.hidden;
    libraryStack.toggleAttribute('data-reading', Boolean(state.book) && !pulling);
    for (const scene of scenes) scene.hidden = scene.id !== state.scene;
    for (const step of document.querySelectorAll('[data-step]')) {
      if (step.dataset.step === state.scene) step.setAttribute('aria-current', 'step');
      else step.removeAttribute('aria-current');
    }
    if (focus && sceneChanged) window.scrollTo({ top: 0, behavior: 'instant' });
    if (state.scene === 'prepare') {
      const previousPage = pageChanged ? captureSheet('#prepare-entry') : null;
      makeReader('prepare', prepIds, state.item, id => 'prepare/' + id, id => cards.get(id)[lang][0]);
      guideBody(document.querySelector('#prepare-entry'), cards.get(state.item), true);
      if (pageChanged) turnPaper('prepare', prepIds.indexOf(old.item) > prepIds.indexOf(state.item), sceneChanged, previousPage);
      if (fromTerminal && !reduced.matches) {
        folderAnimation?.cancel();
        // The folder rises from the desk toward the reader, overshoots a hair and settles like a held object.
        folderAnimation = document.querySelector('.document-spread').animate([
          { transform: 'perspective(1350px) translateY(58px) rotateX(24deg) scale(.8)', opacity: .5 },
          { transform: 'perspective(1350px) translateY(-4px) rotateX(-1.5deg) scale(1.006)', opacity: 1, offset: .72 },
          { transform: 'perspective(1350px) translateY(0) rotateX(0deg) scale(1)', opacity: 1 },
        ], { duration: 950, easing: 'cubic-bezier(.22,.8,.3,1)' });
      }
      if (focus) {
        if (sceneChanged) focusTarget(document.querySelector('#prepare-title'), false);
        else keepPlace(document.querySelector('#prepare-entry h2'));
      }
    }
    const previousBook = state.book && pageChanged && old.book === state.book ? captureSheet('#book-entry') : null;
    drawBook(state);
    if (state.scene === 'top') {
      if (reduced.matches) drawFlight();
      else requestFlight();
      if (location.hash === '#runway' && (focus || sceneChanged)) jumpToLanding(focus);
      else if (focus) focusTarget(document.querySelector('#journey-title'), false);
    }
    if (state.scene === 'explore' && focus) {
      if (!state.book) {
        const control = books.find(book => book.dataset.journeyBook === old.book);
        if (control) {
          control.focus({ preventScroll: true });
          control.scrollIntoView({ block: 'nearest' });
        } else {
          focusTarget(document.querySelector('#explore-title'), false);
        }
      } else if (pulling) {
        // On a phone the HTML book buttons sit below the 3D shelf; bring the shelf into view so the pull-out is seen.
        if (matchMedia('(max-width: 760px)').matches) document.querySelector('#library-scene').scrollIntoView({ block: 'center', behavior: 'smooth' });
        const owner = document.activeElement;
        finishShelfReveal = () => {
          clearTimeout(revealBook);
          finishShelfReveal = null;
          if (current !== state) return;
          libraryStack.setAttribute('data-reading', '');
          // The shelf shrinks to its strip first; the title's position is only known once that is done.
          const settle = () => { if (current === state && document.activeElement === owner) focusTarget(bookHeading, true); };
          setTimeout(settle, reduced.matches ? 0 : 480);
        };
        revealBook = setTimeout(finishShelfReveal, 2600);
      } else if (old.book === state.book) {
        keepPlace(document.querySelector('#book-entry h3'));
      } else {
        focusTarget(bookHeading, true);
      }
    }
    if (state.book && pageChanged) {
      const ids = bookIds[state.book];
      if (old.book === state.book) turnPaper('book', ids.indexOf(old.item) > ids.indexOf(state.item), false, previousBook);
    }
  }

  function navigate(hash, fromShelf = false, throughTerminal = false) {
    stopLandingPlayback();
    clearTimeout(revealBook);
    finishShelfReveal = null;
    closeDoors();
    sceneTransition?.skipTransition();
    const airportEntrance = throughTerminal && current.scene === 'top' && hash === '#prepare';
    if (airportEntrance && location.hash !== '#runway') history.replaceState(null, '', '#runway');
    if (location.hash !== hash) history.pushState(null, '', hash);
    if (hash === '#top') window.scrollTo({ top: 0, behavior: 'instant' });
    const update = () => render(true, fromShelf);
    if (airportEntrance && !reduced.matches) {
      intro.setAttribute('data-airport-entering', '');
      doors.hidden = false;
      main.inert = true;
      const duration = Number.parseFloat(getComputedStyle(doors).getPropertyValue('--passage-ms'));
      intro.flightRenderer?.beginTerminal(duration);
      doorTimer = setTimeout(() => {
        main.inert = false;
        render(true, false, true);
      }, duration * .79);
      doorFinish = setTimeout(closeDoors, duration);
      return;
    }
    const libraryEntrance = current.scene === 'prepare' && hash === '#explore';
    if (libraryEntrance && !reduced.matches && document.startViewTransition) {
      sceneTransition = document.startViewTransition(update);
    } else {
      update();
      if (libraryEntrance && !reduced.matches) {
        document.querySelector('.library-head').animate([
          { opacity: .35, transform: 'translateY(12px)' },
          { opacity: 1, transform: 'translateY(0)' },
        ], { duration: 410, easing: 'ease-out' });
      }
    }
  }

  function closeDoors() {
    clearTimeout(doorTimer);
    clearTimeout(doorFinish);
    main.inert = false;
    doors.hidden = true;
    intro.removeAttribute('data-airport-entering');
    intro.flightRenderer?.endTerminal();
  }

  document.addEventListener('click', event => {
    const anchor = event.target.closest('a[data-journey-link]');
    if (!anchor || event.defaultPrevented || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey || event.button !== 0) return;
    event.preventDefault();
    navigate(anchor.hash, false, Boolean(anchor.closest('.flight-final')));
  });

  document.querySelector('.skip').addEventListener('click', event => {
    event.preventDefault();
    if (!doors.hidden) {
      closeDoors();
      render(true);
      return;
    }
    focusTarget(document.querySelector('#' + current.scene + ' h1'), true);
  });

  books.forEach(book => book.addEventListener('click', () => navigate('#book-' + book.dataset.journeyBook, true)));
  function followHistory() {
    if (renderedUrl === location.href && doors.hidden) return;
    stopLandingPlayback();
    clearTimeout(revealBook);
    finishShelfReveal = null;
    closeDoors();
    sceneTransition?.skipTransition();
    render(true);
  }
  window.addEventListener('popstate', followHistory);
  window.addEventListener('hashchange', followHistory);
  document.querySelector('#library-scene').addEventListener('journeybookopened', event => {
    if (event.detail !== current.book) return;
    libraryStack.setAttribute('data-reading', '');
    finishShelfReveal?.();
  });

  search.addEventListener('submit', event => {
    event.preventDefault();
    const input = search.querySelector('input');
    const text = normalizeGuideQuery(input.value);
    const query = text.replaceAll(' ', '');
    const list = [...cards.values()].filter(item => query && item.keywords.some(value => {
      const keyword = normalizeGuideQuery(value);
      if (/^[a-z0-9 ]+$/u.test(keyword)) return (' ' + text + ' ').includes(' ' + keyword + ' ');
      return query.includes(keyword.replaceAll(' ', ''));
    }));
    const dict = strings();
    results.replaceChildren(...list.map(item => {
      const row = document.createElement('li');
      const book = Object.keys(bookIds).find(key => bookIds[key].includes(item.id));
      const route = book ? 'book-' + book + '/' + item.id : 'prepare/' + item.id;
      row.append(link(item[lang][0], route));
      return row;
    }));
    searchStatus.textContent = list.length ? dict.resultCount(list.length) : dict.noResults;
  });

  return nextLanguage => {
    const changed = lang !== nextLanguage;
    lang = nextLanguage;
    search.querySelector('input').placeholder = guideCopy[lang].placeholder;
    if (changed && searchStatus.textContent) search.dispatchEvent(new Event('submit', { cancelable: true }));
    if (doors.hidden || current.scene !== 'top') render();
    // Arriving from another page with a book link (interviews → #stories): show the open book, not the page top.
    if (!arrived) {
      arrived = true;
      if (current.book) requestAnimationFrame(() => focusTarget(bookHeading, true));
    }
  };
}

// Writes the intro title stroke by stroke with the pen data from assets/journey-pen.js.
// Screen readers get the plain text once; the drawn glyphs are hidden from them.
let penMasks = 0;
function penWrite(heading) {
  const text = heading.textContent.trim();
  const data = window.journeyPenTitles?.[text];
  if (!data) return;
  const svg = (tag, attrs) => {
    const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
    Object.entries(attrs).forEach(([key, value]) => node.setAttribute(key, value));
    return node;
  };
  const reader = document.createElement('span');
  reader.className = 'pen-sr';
  reader.textContent = text;
  const parts = [];
  data.words.forEach((word, index) => {
    if (index && data.space) parts.push(document.createTextNode(' '));
    const [x, y, width, height] = word.vb;
    const unit = word.h * data.scale / height; // em per font unit
    const box = svg('svg', { class: 'pen-glyphs', viewBox: word.vb.join(' '), 'aria-hidden': 'true', focusable: 'false' });
    // The view box has padding around the glyphs; pull it back so words sit on the text baseline.
    Object.assign(box.style, {
      width: `${width * unit}em`,
      height: `${height * unit}em`,
      margin: `${y * unit}em ${x * unit}em`,
      verticalAlign: `${-(word.base * data.scale + y * unit)}em`,
    });
    const id = `pen-mask-${++penMasks}`;
    const mask = svg('mask', { id, maskUnits: 'userSpaceOnUse', x, y, width, height });
    word.strokes.forEach(stroke => {
      const line = svg('path', { d: stroke.d, class: 'pen-stroke', 'stroke-width': stroke.w, pathLength: 1 });
      line.style.setProperty('--pen-at', `${stroke.t[0]}ms`);
      line.style.setProperty('--pen-for', `${stroke.t[1]}ms`);
      mask.append(line);
    });
    box.append(mask, svg('path', { d: word.fill, class: 'pen-ink', mask: `url(#${id})` }));
    parts.push(box);
  });
  heading.replaceChildren(reader, ...parts);
  // The 3D scene blocks the main thread while it builds; start writing once its first frame is out.
  heading.classList.add('pen-waiting');
  const scene = heading.closest('.journey');
  const start = () => requestAnimationFrame(() => requestAnimationFrame(() => heading.classList.remove('pen-waiting')));
  if (!scene || scene.hasAttribute('data-live-camera')) return start();
  const watch = new MutationObserver(() => {
    if (!scene.hasAttribute('data-live-camera')) return;
    watch.disconnect();
    start();
  });
  watch.observe(scene, { attributes: true, attributeFilter: ['data-live-camera'] });
  setTimeout(() => { watch.disconnect(); start(); }, 1500);
}

function setLanguage(lang) {
  const dict = { ...copy[lang], ...guideCopy[lang], ...journeyCopy[lang], ...arrivalCopy[lang], ...flowCopy[lang] };
  document.documentElement.lang = lang;
  document.title = document.querySelector('#interview-people') ? `${dict.stories} · ${dict.title}` : dict.title;
  document.querySelectorAll('[data-t]').forEach(el => {
    if (el.dataset.t === 'intro') el.innerHTML = dict.intro;
    else el.textContent = dict[el.dataset.t];
  });
  const journeyHeading = document.querySelector('#journey-title');
  if (journeyHeading) penWrite(journeyHeading);
  document.querySelectorAll('[data-aria]').forEach(el => el.setAttribute(el.tagName === 'IMG' ? 'alt' : 'aria-label', dict[el.dataset.aria]));
  document.querySelectorAll('[data-lang]').forEach(el => el.setAttribute('aria-pressed', String(el.dataset.lang === lang)));
  document.querySelectorAll('[data-languages]').forEach(picker => {
    const name = picker.querySelector(`[data-lang="${lang}"]`).textContent;
    const current = picker.querySelector('.lang-current');
    current.textContent = name;
    current.lang = lang;
    picker.querySelector('summary').setAttribute('aria-label', `${dict.language}: ${name}`);
  });
  document.querySelectorAll('[data-localized-link]').forEach(link => {
    const url = new URL(link.href);
    if (lang !== 'ko') url.searchParams.set('lang', lang);
    else url.searchParams.delete('lang');
    link.href = url.href;
  });
  updateJourneyLanguage(lang);
  if (document.querySelector('#interviews')) renderInterviews(lang);
  updateVideoLanguages.forEach(update => update(lang));
}

document.querySelectorAll('[data-lang]').forEach(el => el.addEventListener('click', () => {
  const lang = el.dataset.lang;
  if (location.protocol !== 'file:') {
    const url = new URL(location.href);
    if (lang === 'ko') url.searchParams.delete('lang');
    else url.searchParams.set('lang', lang);
    history.replaceState(null, '', url);
  }
  setLanguage(lang);
  const picker = el.closest('[data-languages]');
  if (picker) {
    picker.open = false;
    picker.querySelector('summary').focus();
  }
}));
// Escape or a click elsewhere closes the language list, as with any menu.
document.addEventListener('keydown', event => {
  const picker = event.key === 'Escape' && document.querySelector('[data-languages][open]');
  if (picker) {
    picker.open = false;
    picker.querySelector('summary').focus();
  }
});
document.addEventListener('click', event => {
  document.querySelectorAll('[data-languages][open]').forEach(picker => {
    if (!picker.contains(event.target)) picker.open = false;
  });
});
const requestedLanguage = new URLSearchParams(location.search).get('lang');
const initialLanguage = Object.hasOwn(copy, requestedLanguage) ? requestedLanguage : 'ko';
const updateVideoLanguages = setupVideos(initialLanguage);
const updateJourneyLanguage = setupJourney();
setLanguage(initialLanguage);
