/**
 * Bayan (بيان) · Complete Bilingual (DE ↔ AR) Arabic Learning Program Controller
 * Modules:
 * 1. Articulation & Writing Pad (28 letters, vocal-tract SVG, 4 forms, short & long vowels, interactive trace canvas)
 * 2. Grand Carousel (Hören · Sehen · Sprechen / الاستماع · المشاهدة · النطق)
 * 3. Word Pairs & Groups Builder (Multi-letter selection, Minimal & Vowel pairs, Custom carousel launcher)
 * 4. Interactive Practice & Quiz (Audio-Image Quiz, Letter Position Quiz, Minimal/Vowel Pair Ear Test)
 * 5. Template & Media Studio (Image/Audio Upload, URL Fetch, Mic Record into Template, Python TTS, JSON Export/Import)
 */

(function () {
  'use strict';

  const I18N = {
    de: {
      brandTitle: 'Bayan · Arabisch lernen',
      brandSub: 'Stufe 1 · Hören · Sehen · Sprechen',
      navArt: 'Artikulation',
      navCarousel: 'Karussell',
      navPairs: 'Wortpaare',
      navQuiz: 'Üben & Quiz',
      navStudio: 'Template & Medien',
      slowToggle: '0,65×',
      artHeading: 'Arabisch lernen · Schritt 1: Artikulation & Buchstaben',
      artLead: 'Trainiere zuerst jeden der 28 Laute mit Mundraum-Diagramm, Schreibübung, allen vier Buchstabenformen sowie Kurz- und Langvokalen.',
      listenLetter: 'Laut hören',
      openInCarousel: 'Im Karussell →',
      makhrajLabel: 'Artikulationsort (Makhraj)',
      howToTitle: 'So sprichst du den Laut aus',
      tipTitle: 'Merkhilfe & Deutsch-Vergleich',
      writeTitle: 'Schreibübung · Buchstabe nachzeichnen',
      writeSub: 'Zeichne den Buchstaben direkt mit Maus oder Finger von rechts nach links nach.',
      clearCanvas: 'Löschen',
      formsTitle: 'Buchstabenformen nach Position',
      vowelsTitle: 'Kurzvokale & Langvokale',
      vowelsSub: 'Klicke auf eine Silbe, um den Unterschied in der Vokallänge zu hören.',
      playAllVowels: 'Alle abspielen',
      shortVowelsLabel: 'Kurzvokale (Harakat · kurzer Takt)',
      longVowelsLabel: 'Langvokale (Madd · doppelte Dehnung)',
      posWordsTitle: 'Wörter nach Position (Anfang · Mitte · Ende)',
      posWordsSub: 'Klicke ein Bild an, um es groß im Hören–Sehen–Sprechen Karussell zu öffnen.',
      carouselHeading: 'Hören · Sehen · Sprechen',
      resetBtn: 'Zurücksetzen',
      statementKicker: 'Aussage · Beispielsatz',
      listenStatement: 'Aussage hören',
      pillarHear: 'Hören',
      listenWord: 'Wort anhören',
      listenSlow: 'Langsam (0,65×)',
      pillarSee: 'Sehen',
      highlightLetter: 'Buchstabe markieren',
      artTipBtn: 'Artikulations-Tipp',
      openDiagram: 'Mund-Diagramm →',
      pillarSpeak: 'Sprechen',
      recordBtn: 'Nachsprechen aufnehmen',
      stopRecordBtn: 'Aufnahme stoppen…',
      playRecBtn: 'Aufnahme abspielen',
      speechCheckBtn: 'Sprach-Check',
      pairsHeading: 'Wortpaare & Gruppen auswählen',
      pairsLead: 'Wähle Buchstaben, Positionen, Kurz-/Langvokale und Minimalpaare aus — und starte daraus dein eigenes Lern-Karussell.',
      launchCarousel: 'Auswahl im Karussell starten',
      builderStep1: '1. Buchstaben & Gruppen wählen',
      builderSub: 'Klicke einzelne Buchstaben oder eine ganze Artikulationsgruppe an.',
      grp1Btn: 'Lektion 1 (ا ب ت ث)',
      throatBtn: 'Rachenlaute',
      emphBtn: 'Emphatische',
      clearSelBtn: 'Leeren',
      posLabel: 'Position:',
      posInitial: 'Am Anfang',
      posMedial: 'In der Mitte',
      posFinal: 'Am Ende',
      vowelLabel: 'Vokale:',
      vowelShort: 'Kurzvokale',
      vowelLong: 'Langvokale',
      builderStep2: '2. Wörterpaare trainieren (Kurz ↔ Lang & Minimalpaare)',
      pairsSub: 'Höre beide Wörter im Wechsel und aktiviere Paare für dein Karussell.',
      catAll: 'Alle Paare',
      catVowel: 'Kurz ↔ Lang',
      catArt: 'Artikulation',
      quizHeading: 'Interaktives Arabisch-Quiz & Hörtraining',
      quizLead: 'Teste dein Gehör, erkenne Bilder und Wörter, bestimme Buchstabenpositionen und meistere Kurz- vs. Langvokale.',
      qModeAudioImg: 'Hör- & Bilder-Quiz',
      qModePosition: 'Buchstaben-Position',
      qModePairs: 'Kurz/Lang & Minimalpaare',
      nextQuestion: 'Nächste Frage →',
      studioHeading: 'Template-Studio · Bilder & Aussprache laden',
      studioLead: 'Lade eigene Bilder und Aussprache-Aufnahmen hoch, importiere per URL, erstelle neue Wörter oder exportiere dein Template als JSON.',
      exportJson: 'Template JSON exportieren',
      importJson: 'Template JSON importieren',
      studioLoadTitle: 'Bild & Aussprache für ein Wort laden',
      studioLoadSub: 'Wähle Buchstabe und Wort, lade Datei oder URL oder nimm deine eigene Aussprache auf.',
      letterLabel: 'Buchstabe',
      wordLabel: 'Wort',
      imgLoadTitle: 'Bild laden (Upload oder URL)',
      uploadImgBtn: 'Bild hochladen',
      fetchUrlBtn: 'Von URL laden',
      audioLoadTitle: 'Aussprache laden (Audio, Aufnahme oder TTS)',
      audioTargetLabel: 'Ziel',
      optWordAudio: 'Wort-Aussprache',
      optStmtAudio: 'Aussage / Beispielsatz',
      uploadAudioBtn: 'Audio hochladen',
      fetchAudioBtn: 'Audio-URL laden',
      studioRecBtn: 'Direkt einsprechen & speichern',
      studioTtsBtn: 'Python TTS (MP3)',
      addWordTitle: 'Neues Wort & Aussage hinzufügen',
      addWordSub: 'Erweitere jeden Buchstaben um weitere Wörter für dein Karussell.',
      arWordLabel: 'Arabisches Wort (mit Harakat)',
      latinLabel: 'Lautschrift',
      deMeaningLabel: 'Bedeutung',
      stmtArLabel: 'Aussage / Beispielsatz (Arabisch)',
      stmtLatinLabel: 'Aussage Lautschrift',
      stmtDeLabel: 'Aussage Bedeutung',
      saveWordBtn: 'Wort im Template speichern',
      allLettersOpt: 'Alle 28 Buchstaben',
      allPosOpt: 'Alle Positionen',
      allVowelsOpt: 'Kurz- & Langvokale',
      allShort: 'Alle',
      masteredYes: 'Gemeistert ✓',
      masteredNo: 'Als gelernt markieren',
      liveTts: 'Live Arabisch TTS',
      savedAudio: 'Eigene Audio-Datei',
      comparePairBtn: 'A ↔ B im Wechsel hören',
      addForCarousel: 'Für Karussell wählen',
    },
    ar: {
      brandTitle: 'بَيَان · تَعَلُّمُ العَرَبِيَّة',
      brandSub: 'المستوى الأوّل · الاستماع · المشاهدة · النطق',
      navArt: 'المخارج والكتابة',
      navCarousel: 'العرض الدوّار',
      navPairs: 'الأزواج والمجموعات',
      navQuiz: 'التدريب والاختبار',
      navStudio: 'القالب والوسائط',
      slowToggle: 'بطيء 0.65×',
      artHeading: 'تعلّم العربية · الخطوة ١: المخارج والحروف والكتابة',
      artLead: 'تدرّب أوّلاً على مخارج الحروف الـ ٢٨ بالرسم التوضيحي، ولوحة الكتابة، والأشكال الأربعة، والحركات القصيرة والمدود.',
      listenLetter: 'استمع للصوت',
      openInCarousel: 'في العرض الدوّار ←',
      makhrajLabel: 'مَخْرَجُ الحَرْف',
      howToTitle: 'كيف تنطق الحرف بطريقة صحيحة؟',
      tipTitle: 'نصيحة تدريبية',
      writeTitle: 'تدريب الكتابة · ارسم الحرف بيدك',
      writeSub: 'تتبّع شكل الحرف من اليمين إلى اليسار بالماوس أو الإصبع.',
      clearCanvas: 'مسح اللوحة',
      formsTitle: 'أشكال الحرف حسب موضعه في الكلمة',
      vowelsTitle: 'الحركات القصيرة والمدود الطويلة',
      vowelsSub: 'انقر على أي مقطعٍ لتستمع إلى الفرق في طول الصوت.',
      playAllVowels: 'تشغيل الكلّ',
      shortVowelsLabel: 'الحركات القصيرة (الفتحة · الكسرة · الضمة · السكون)',
      longVowelsLabel: 'حروف المدّ الطويلة (الألف · الياء · الواو)',
      posWordsTitle: 'كلمات الحرف (البداية · الوسط · النهاية)',
      posWordsSub: 'انقر على أي صورةٍ لفتحها بحجمٍ كبير في العرض الدوّار.',
      carouselHeading: 'الاستماع · المشاهدة · النطق',
      resetBtn: 'إعادة تعيين',
      statementKicker: 'العِبَارَة · الجُمْلَةُ التَّوْضِيحِيَّة',
      listenStatement: 'استمع للعبارة',
      pillarHear: 'الاستماع',
      listenWord: 'استمع للكلمة',
      listenSlow: 'بطيء (0.65×)',
      pillarSee: 'المشاهدة',
      highlightLetter: 'تمييز الحرف المقصود',
      artTipBtn: 'تلميح المخرج',
      openDiagram: 'مخطّط المخرج ←',
      pillarSpeak: 'النطق',
      recordBtn: 'سجّل نطقك للمقارنة',
      stopRecordBtn: 'إيقاف التسجيل…',
      playRecBtn: 'استمع لتسجيلك',
      speechCheckBtn: 'فحص النطق',
      pairsHeading: 'اختيار أزواج الكلمات والمجموعات حسب الحرف',
      pairsLead: 'اختر الحروف والمواضع والحركات والمدود وأزواج النطق — وابدأ عرضاً دوّاراً مخصّصاً لاختيارك.',
      launchCarousel: 'ابدأ العرض الدوّار لاختيارك',
      builderStep1: '١. اختر الحروف والمجموعات',
      builderSub: 'انقر على الحروف المطلوبة أو اختر مجموعة كاملة.',
      grp1Btn: 'الدرس ١ (ا ب ت ث)',
      throatBtn: 'حروف الحلق',
      emphBtn: 'حروف الإطباق',
      clearSelBtn: 'مسح',
      posLabel: 'الموضع:',
      posInitial: 'فِي البِدَايَة',
      posMedial: 'فِي الوَسَط',
      posFinal: 'فِي النِّهَايَة',
      vowelLabel: 'الصوت:',
      vowelShort: 'حركات قصيرة',
      vowelLong: 'مدود طويلة',
      builderStep2: '٢. تدريب أزواج الكلمات (قصير ↔ طويل وثنائيات المخارج)',
      pairsSub: 'استمع للكلمتين بالتتابع وحدّد الأزواج للعرض الدوّار.',
      catAll: 'جميع الأزواج',
      catVowel: 'قصير ↔ طويل',
      catArt: 'المخارج',
      quizHeading: 'الاختبار التفاعلي والتدريب السمعي',
      quizLead: 'اختبر سمعك وتعرّف على الصور والكلمات ومواضع الحروف والفرق بين القصير والطويل.',
      qModeAudioImg: 'اختبار الاستماع والصور',
      qModePosition: 'موضع الحرف في الكلمة',
      qModePairs: 'ثنائيات القصير والطويل',
      nextQuestion: 'السؤال التالي ←',
      studioHeading: 'استوديو القالب · تحميل الصور والنطق',
      studioLead: 'ارفع صوراً وتسجيلات نطقٍ خاصّة بكل كلمة أو عبر رابط، أو أضف كلماتٍ جديدة وصدّر القالب بصيغة JSON.',
      exportJson: 'تصدير القالب (JSON)',
      importJson: 'استيراد قالب (JSON)',
      studioLoadTitle: 'تحميل صورة ونطق لكلمة',
      studioLoadSub: 'اختر الحرف والكلمة، وارفع ملفاً أو جلبه من رابط أو سجّل صوتك مباشرةً.',
      letterLabel: 'الحرف',
      wordLabel: 'الكلمة',
      imgLoadTitle: 'تحميل صورة (رفع أو رابط)',
      uploadImgBtn: 'رفع الصورة',
      fetchUrlBtn: 'تحميل من رابط',
      audioLoadTitle: 'تحميل النطق (ملف، تسجيل أو توليد آلي)',
      audioTargetLabel: 'الهدف',
      optWordAudio: 'نطق الكلمة',
      optStmtAudio: 'نطق العبارة',
      uploadAudioBtn: 'رفع الصوت',
      fetchAudioBtn: 'تحميل من رابط',
      studioRecBtn: 'تسجيل الصوت وحفظه مباشرةً',
      studioTtsBtn: 'توليد نطق MP3',
      addWordTitle: 'إضافة كلمة وعبارة جديدة',
      addWordSub: 'أضف كلماتٍ جديدةً لأي حرفٍ لتظهر في العرض الدوّار.',
      arWordLabel: 'الكلمة العربية (بالتشكيل)',
      latinLabel: 'التقطيع / النطق',
      deMeaningLabel: 'الوصف / المعنى',
      stmtArLabel: 'العبارة / الجملة التوضيحية',
      stmtLatinLabel: 'توضيح إضافي',
      stmtDeLabel: 'معنى العبارة',
      saveWordBtn: 'حفظ الكلمة في القالب',
      allLettersOpt: 'جميع الحروف (٢٨)',
      allPosOpt: 'جميع المواضع',
      allVowelsOpt: 'القصيرة والمدود',
      allShort: 'الكلّ',
      masteredYes: 'تمّ إتقانه ✓',
      masteredNo: 'تحديد كمُتقَن',
      liveTts: 'نطق عربي مباشر',
      savedAudio: 'ملف صوتي محفوظ',
      comparePairBtn: 'استمع للكلمتين بالتتابع',
      addForCarousel: 'إضافة للعرض الدوّار',
      zipUpdateTitle: 'النظام · تحديث البرنامج عبر ملف ZIP والنسخ الاحتياطية',
      zipUpdateSub: 'ارفع ملف تحديث ZIP أو أدخل رابطاً مباشراً. يتم إنشاء نسخة احتياطية تلقائياً قبل كل تحديث مع حفظ تقدّمك.',
      exportZipBtn: 'تصدير حزمة ZIP',
      uploadZipHeading: 'تثبيت تحديث ZIP (ملف أو رابط)',
      applyZipBtn: 'تثبيت التحديث',
      applyZipUrlBtn: 'تحديث من رابط ZIP',
      backupsHeading: 'النسخ الاحتياطية التلقائية (استعادة)',
    },
  };

  const state = {
    lang: localStorage.getItem('bayan_lang') || 'de',
    template: null,
    progress: { mastered_letters: new Set(), mastered_words: new Set(), quiz_correct: 0, quiz_total: 0 },
    activeView: 'articulation',
    activeZoneFilter: 'all',
    activeLetterId: 'alif',

    carouselCards: [],
    carouselIndex: 0,
    highlightTargetLetter: true,

    selectedLetters: new Set(),
    selectedPositions: new Set(),
    selectedVowels: new Set(),
    selectedPairs: new Set(),
    activePairCategory: 'all',

    quizMode: 'audio_image',
    currentQuestion: null,
    quizAnswered: false,

    activeAudioEl: null,
    mediaRecorder: null,
    recordedChunks: [],
    recordedAudioUrl: null,
    isRecording: false,
    studioRecorder: null,
    studioRecording: false,
  };

  const $ = (id) => document.getElementById(id);
  const t = (key) => (I18N[state.lang] && I18N[state.lang][key]) || I18N.de[key] || key;

  function showToast(msg, duration = 2500) {
    const el = $('toast');
    if (!el) return;
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => el.classList.remove('show'), duration);
  }

  function escapeHtml(str) {
    return String(str || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function highlightArabicLetter(word, targetLetter, enabled = true) {
    if (!enabled || !targetLetter || targetLetter.length > 2) return escapeHtml(word);
    const alifVariants = new Set(['ا', 'أ', 'إ', 'آ']);
    const isAlif = targetLetter === 'ا';
    const diacriticRe = /[\u064B-\u065F\u0670]/;
    const chars = Array.from(word);
    let out = '';
    let i = 0;
    while (i < chars.length) {
      const ch = chars[i];
      let cluster = ch;
      let j = i + 1;
      while (j < chars.length && diacriticRe.test(chars[j])) {
        cluster += chars[j];
        j++;
      }
      const match = isAlif ? alifVariants.has(ch) : ch === targetLetter;
      out += match ? `<span class="target-hl">${escapeHtml(cluster)}</span>` : escapeHtml(cluster);
      i = j;
    }
    return out;
  }

  // =========================================================================
  // Language Switcher (DE ↔ AR)
  // =========================================================================
  function applyLanguageUI() {
    const isAr = state.lang === 'ar';
    document.documentElement.lang = isAr ? 'ar' : 'de';
    document.documentElement.dir = isAr ? 'rtl' : 'ltr';
    localStorage.setItem('bayan_lang', state.lang);

    $('btn-lang-de').classList.toggle('active', !isAr);
    $('btn-lang-ar').classList.toggle('active', isAr);

    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const key = el.getAttribute('data-i18n');
      if (key && I18N[state.lang][key]) el.textContent = I18N[state.lang][key];
    });

    if (state.template) {
      renderZoneFilters();
      renderLetterRibbon();
      renderArticulationDetail();
      populateCarouselDropdowns();
      renderCarouselCard();
      renderFilmstrip();
      renderMultiLetterBuilder();
      renderWordPairs();
      updateSelectionBadge();
      populateStudioDropdowns();
      updateProgressUI();
      if (state.activeView === 'quiz') generateQuizQuestion();
    }
  }

  // =========================================================================
  // Progress Sync
  // =========================================================================
  async function loadProgress() {
    try {
      const resp = await fetch('/api/progress');
      const data = await resp.json();
      state.progress.mastered_letters = new Set(data.mastered_letters || []);
      state.progress.mastered_words = new Set(data.mastered_words || []);
      state.progress.quiz_correct = data.quiz_correct || 0;
      state.progress.quiz_total = data.quiz_total || 0;
      updateProgressUI();
    } catch (e) {
      // ignore offline
    }
  }

  async function saveProgress() {
    updateProgressUI();
    try {
      await fetch('/api/progress', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          mastered_letters: Array.from(state.progress.mastered_letters),
          mastered_words: Array.from(state.progress.mastered_words),
          quiz_correct: state.progress.quiz_correct,
          quiz_total: state.progress.quiz_total,
        }),
      });
    } catch (e) {
      // ignore
    }
  }

  function updateProgressUI() {
    const mCount = state.progress.mastered_letters.size;
    $('header-progress-text').textContent = `${mCount} / 28 ✓`;
    $('quiz-score-badge').textContent = `${state.progress.quiz_correct} / ${state.progress.quiz_total} ✓`;
  }

  // =========================================================================
  // Audio Engine
  // =========================================================================
  function isSlowMode(forceSlow) {
    if (typeof forceSlow === 'boolean') return forceSlow;
    const toggle = $('global-slow-toggle');
    return toggle ? toggle.checked : false;
  }

  function stopAudio() {
    if (state.activeAudioEl) {
      state.activeAudioEl.pause();
      state.activeAudioEl = null;
    }
    if ('speechSynthesis' in window) window.speechSynthesis.cancel();
  }

  function pickArabicVoice() {
    if (!('speechSynthesis' in window)) return null;
    const voices = window.speechSynthesis.getVoices() || [];
    return voices.find((v) => v.lang && v.lang.toLowerCase() === 'ar-sa') ||
           voices.find((v) => v.lang && v.lang.toLowerCase().startsWith('ar')) || null;
  }

  function playArabicAudio(text, customAudioUrl = '', options = {}) {
    stopAudio();
    const slow = isSlowMode(options.slow);
    const onEnd = options.onEnd || (() => {});
    if (customAudioUrl) {
      const audio = new Audio(customAudioUrl);
      audio.playbackRate = slow ? 0.7 : 1.0;
      state.activeAudioEl = audio;
      audio.onended = onEnd;
      audio.onerror = () => speakViaWebSpeech(text, slow, onEnd);
      audio.play().catch(() => speakViaWebSpeech(text, slow, onEnd));
      return;
    }
    speakViaWebSpeech(text, slow, onEnd);
  }

  function speakViaWebSpeech(text, slow, onEnd) {
    if (!('speechSynthesis' in window)) { onEnd(); return; }
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = 'ar-SA';
    utter.rate = slow ? 0.65 : 0.94;
    const voice = pickArabicVoice();
    if (voice) utter.voice = voice;
    utter.onend = onEnd;
    utter.onerror = onEnd;
    window.speechSynthesis.speak(utter);
  }

  // =========================================================================
  // Navigation
  // =========================================================================
  function switchView(viewName) {
    state.activeView = viewName;
    document.querySelectorAll('.nav-tab').forEach((btn) => btn.classList.toggle('active', btn.dataset.view === viewName));
    document.querySelectorAll('.view-section').forEach((sec) => sec.classList.toggle('active', sec.id === `view-${viewName}`));
    if (viewName === 'carousel') renderCarouselCard();
    if (viewName === 'quiz' && !state.currentQuestion) generateQuizQuestion();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  // =========================================================================
  // VIEW 1: ARTICULATION + INTERACTIVE TRACE CANVAS
  // =========================================================================
  function getLetterById(id) {
    return (state.template.letters || []).find((l) => l.id === id) || state.template.letters[0];
  }

  function getFilteredLetters() {
    const letters = state.template.letters || [];
    return state.activeZoneFilter === 'all' ? letters : letters.filter((l) => l.zone === state.activeZoneFilter);
  }

  function renderZoneFilters() {
    const container = $('art-zone-filters');
    const isAr = state.lang === 'ar';
    const zones = state.template.zones || [];
    container.innerHTML = [
      `<button class="pill-tab ${state.activeZoneFilter === 'all' ? 'active' : ''}" data-zone="all">${isAr ? 'الكلّ (28)' : 'Alle (28)'}</button>`,
      ...zones.map((z) => `<button class="pill-tab ${state.activeZoneFilter === z.id ? 'active' : ''}" data-zone="${z.id}">${escapeHtml(isAr ? z.name_ar : z.name_de)}</button>`),
    ].join('');
    container.querySelectorAll('.pill-tab').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.activeZoneFilter = btn.dataset.zone;
        renderZoneFilters();
        renderLetterRibbon();
        const filtered = getFilteredLetters();
        if (filtered.length && !filtered.some((l) => l.id === state.activeLetterId)) {
          state.activeLetterId = filtered[0].id;
          renderArticulationDetail();
        }
      });
    });
  }

  function renderLetterRibbon() {
    const ribbon = $('letter-ribbon');
    const isAr = state.lang === 'ar';
    ribbon.innerHTML = getFilteredLetters().map((l) => {
      const isMastered = state.progress.mastered_letters.has(l.id);
      return `<button class="letter-chip ${l.id === state.activeLetterId ? 'active' : ''} ${isMastered ? 'mastered' : ''}" data-letter-id="${l.id}">
        <span class="letter-chip-ar" lang="ar">${l.letter}</span>
        <span class="letter-chip-name">${escapeHtml(isAr ? l.name_ar : l.name_de)}</span>
      </button>`;
    }).join('');

    ribbon.querySelectorAll('.letter-chip').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.activeLetterId = btn.dataset.letterId;
        renderLetterRibbon();
        renderArticulationDetail();
        playArabicAudio(getLetterById(state.activeLetterId).name_ar);
      });
    });
  }

  function renderArticulationDetail() {
    const l = getLetterById(state.activeLetterId);
    if (!l) return;
    const isAr = state.lang === 'ar';

    $('art-hero-letter').textContent = l.letter;
    $('art-letter-name').textContent = isAr ? `حرف ${l.name_ar}` : l.name_de;
    $('art-letter-ar').textContent = l.name_ar;
    $('art-letter-ipa').textContent = l.ipa;
    $('art-letter-group').textContent = isAr ? l.group_ar : l.group_de;

    const isMastered = state.progress.mastered_letters.has(l.id);
    $('master-letter-label').textContent = isMastered ? t('masteredYes') : t('masteredNo');
    $('btn-toggle-master-letter').classList.toggle('btn-teal', isMastered);
    $('btn-toggle-master-letter').classList.toggle('btn-secondary', !isMastered);

    $('vocal-tract-svg').innerHTML = window.renderVocalTractSVG(l.zone, l.letter, state.lang);
    $('art-point-ar').textContent = l.articulation.point_ar;
    $('art-point-de').textContent = isAr ? '' : l.articulation.point_de;
    $('art-how-to').textContent = isAr ? l.articulation.how_to_ar : l.articulation.how_to_de;
    $('art-tip-text').textContent = isAr ? l.articulation.tip_ar : l.articulation.tip_de;

    $('art-badges').innerHTML = `
      <span class="info-badge">${escapeHtml(isAr ? l.articulation.voicing_ar : l.articulation.voicing_de)}</span>
      <span class="info-badge">${escapeHtml(isAr ? l.articulation.airflow_ar : l.articulation.airflow_de)}</span>
      <span class="info-badge">${escapeHtml(isAr ? l.sun_moon_ar : l.sun_moon_de)}</span>
    `;

    $('art-sun-moon').textContent = isAr ? l.sun_moon_ar : l.sun_moon_de;
    $('art-connect-note').textContent = l.connects_left
      ? (isAr ? 'يتّصل بما قبله وبما بعده.' : 'Verbindet nach rechts und nach links.')
      : (isAr ? 'يتّصل بما قبله فقط ولا يتّصل بما بعده!' : 'Verbindet nur nach rechts – nach links bleibt eine Lücke!');

    const formsMeta = [
      { key: 'isolated', de: 'Einzeln', ar: 'مُنْفَصِل' },
      { key: 'initial', de: 'Am Anfang', ar: 'بِدَايَة' },
      { key: 'medial', de: 'In der Mitte', ar: 'وَسَط' },
      { key: 'final', de: 'Am Ende', ar: 'نِهَايَة' },
    ];
    $('art-forms-grid').innerHTML = formsMeta.map((f) => `
      <div class="form-tile">
        <div class="form-tile-ar" lang="ar">${escapeHtml(l.forms[f.key])}</div>
        <div class="form-tile-label">${isAr ? f.ar : f.de}</div>
        ${isAr ? '' : `<div class="form-tile-ar-label" lang="ar">${f.ar}</div>`}
      </div>`).join('');

    const renderVowelTiles = (items, targetId) => {
      const container = $(targetId);
      container.innerHTML = items.map((v) => `
        <button class="vowel-tile" data-ar="${escapeHtml(v.ar)}">
          <div class="vowel-tile-ar" lang="ar" dir="rtl">${escapeHtml(v.ar)}</div>
          ${isAr ? '' : `<div class="vowel-tile-latin">${escapeHtml(v.latin)}</div>`}
          <div class="vowel-duration-bar ${v.duration}"></div>
          <div class="vowel-tile-name">${escapeHtml(isAr ? v.name_ar : v.name_de)}</div>
        </button>`).join('');
      container.querySelectorAll('.vowel-tile').forEach((tile) => {
        tile.addEventListener('click', () => {
          tile.classList.add('playing');
          playArabicAudio(tile.dataset.ar, '', { onEnd: () => tile.classList.remove('playing') });
          setTimeout(() => tile.classList.remove('playing'), 1100);
        });
      });
    };
    renderVowelTiles(l.vowels.short, 'art-short-vowels');
    renderVowelTiles(l.vowels.long, 'art-long-vowels');

    const wordsEl = $('art-positional-words');
    wordsEl.innerHTML = l.words.map((w) => `
      <div class="pos-word-card" data-word-id="${w.id}">
        <div class="pos-word-thumb">
          <img src="${escapeHtml(w.image_url)}" alt="${escapeHtml(w.de)}" loading="lazy" />
          <span class="pos-word-tag">${escapeHtml(isAr ? w.position_label_ar : w.position_label_de)}</span>
        </div>
        <div class="pos-word-body">
          <div class="pos-word-ar" lang="ar" dir="rtl">${highlightArabicLetter(w.ar, l.letter, true)}</div>
          <div class="pos-word-de">${escapeHtml(isAr ? w.hint_ar : `${w.latin} · ${w.de}`)}</div>
        </div>
      </div>`).join('');

    wordsEl.querySelectorAll('.pos-word-card').forEach((card) => {
      card.addEventListener('click', async () => {
        await loadCarouselDeck({ letter_ids: [l.id] }, card.dataset.wordId);
        switchView('carousel');
      });
    });

    resetTraceCanvas(l.letter);
  }

  // Interactive Handwriting Canvas
  let canvasDrawing = false;
  function resetTraceCanvas(letterChar) {
    const canvas = $('letter-trace-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Baseline guide
    ctx.save();
    ctx.strokeStyle = '#E5DDD0';
    ctx.lineWidth = 1.5;
    ctx.setLineDash([6, 6]);
    ctx.beginPath();
    ctx.moveTo(24, 132);
    ctx.lineTo(canvas.width - 24, 132);
    ctx.stroke();

    // Faded Arabic guide glyphs (isolated + initial)
    ctx.setLineDash([]);
    ctx.fillStyle = 'rgba(180, 83, 9, 0.14)';
    ctx.font = 'bold 118px Amiri, serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(letterChar || 'ا', canvas.width * 0.5, 96);
    ctx.restore();
  }

  function setupTraceCanvas() {
    const canvas = $('letter-trace-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const getPos = (e) => {
      const rect = canvas.getBoundingClientRect();
      const clientX = e.touches ? e.touches[0].clientX : e.clientX;
      const clientY = e.touches ? e.touches[0].clientY : e.clientY;
      return {
        x: ((clientX - rect.left) / rect.width) * canvas.width,
        y: ((clientY - rect.top) / rect.height) * canvas.height,
      };
    };

    const start = (e) => {
      e.preventDefault();
      canvasDrawing = true;
      const p = getPos(e);
      ctx.beginPath();
      ctx.moveTo(p.x, p.y);
    };
    const move = (e) => {
      if (!canvasDrawing) return;
      e.preventDefault();
      const p = getPos(e);
      ctx.strokeStyle = '#1C1917';
      ctx.lineWidth = 5.5;
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      ctx.lineTo(p.x, p.y);
      ctx.stroke();
    };
    const end = () => { canvasDrawing = false; };

    canvas.addEventListener('mousedown', start);
    canvas.addEventListener('mousemove', move);
    window.addEventListener('mouseup', end);
    canvas.addEventListener('touchstart', start, { passive: false });
    canvas.addEventListener('touchmove', move, { passive: false });
    canvas.addEventListener('touchend', end);

    $('btn-clear-canvas').addEventListener('click', () => {
      const l = getLetterById(state.activeLetterId);
      resetTraceCanvas(l ? l.letter : 'ا');
    });
  }

  function playAllVowelsSequentially() {
    const l = getLetterById(state.activeLetterId);
    if (!l) return;
    const seq = [...l.vowels.short.slice(0, 3), ...l.vowels.long];
    let idx = 0;
    const next = () => {
      if (idx >= seq.length) return;
      playArabicAudio(seq[idx++].ar, '', { onEnd: () => setTimeout(next, 260) });
    };
    next();
  }

  // =========================================================================
  // VIEW 2: CAROUSEL
  // =========================================================================
  async function loadCarouselDeck(filters = {}, jumpToWordId = null, summaryText = '') {
    const resp = await fetch('/api/carousel', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(filters),
    });
    const data = await resp.json();
    state.carouselCards = data.cards || [];
    state.carouselIndex = 0;
    if (jumpToWordId) {
      const found = state.carouselCards.findIndex((c) => c.id === jumpToWordId);
      if (found >= 0) state.carouselIndex = found;
    }
    const isAr = state.lang === 'ar';
    $('carousel-deck-summary').textContent = summaryText || (
      isAr
        ? `${state.carouselCards.length} بطاقة في العرض الدوّار · صور كبيرة مع الكلمة والعبارة.`
        : `${state.carouselCards.length} Lernkarten im Karussell · Großbild, Buchstabe, Wort & Aussage.`
    );
    renderFilmstrip();
    renderCarouselCard();
  }

  function getCurrentCard() { return state.carouselCards[state.carouselIndex] || null; }

  function renderCarouselCard() {
    const card = getCurrentCard();
    if (!card) return;
    const isAr = state.lang === 'ar';
    resetSpeakingUI();

    $('carousel-img').src = card.image_url;
    $('carousel-img').alt = card.ar;
    $('carousel-pos-badge').textContent = isAr ? (card.position_label_ar || '') : (card.position_label_de || '');
    $('carousel-vowel-badge').textContent = card.vowel_type === 'lang' ? (isAr ? 'مدّ طويل' : 'Langvokal') : (isAr ? 'حركة قصيرة' : 'Kurzvokal');
    $('carousel-letter-char').textContent = card.target_letter || 'ا';
    $('carousel-letter-name').textContent = isAr ? (card.letter_name_ar || '') : (card.letter_name_de || '');

    $('carousel-word-ar').innerHTML = highlightArabicLetter(card.ar, card.target_letter, state.highlightTargetLetter);
    $('carousel-word-latin').textContent = isAr ? (card.syllables || card.ar) : (card.latin || '');
    $('carousel-word-de').textContent = isAr ? (card.hint_ar || '') : (card.de || '');

    $('carousel-stmt-ar').innerHTML = highlightArabicLetter(card.statement_ar || card.ar, card.target_letter, state.highlightTargetLetter);
    $('carousel-stmt-latin').textContent = isAr ? '' : (card.statement_latin || '');
    $('carousel-stmt-de').textContent = isAr ? '' : (card.statement_de || '');
    $('carousel-audio-source').textContent = card.audio_url ? t('savedAudio') : t('liveTts');

    $('carousel-art-point').textContent = isAr ? (card.articulation_point_ar || '') : (card.articulation_point_de || '');
    $('carousel-art-howto').textContent = isAr ? (card.how_to_ar || '') : (card.how_to_de || '');

    const total = state.carouselCards.length;
    const pos = state.carouselIndex + 1;
    $('carousel-counter').textContent = `${pos} / ${total}`;
    $('carousel-progress-fill').style.width = `${(pos / total) * 100}%`;

    const mastered = state.progress.mastered_words.has(card.id);
    $('master-word-label').textContent = mastered ? t('masteredYes') : t('masteredNo');
    $('btn-toggle-master-word').classList.toggle('btn-teal', mastered);
    $('btn-toggle-master-word').classList.toggle('btn-ghost', !mastered);

    $('carousel-filmstrip').querySelectorAll('.film-card').forEach((el, idx) => {
      const act = idx === state.carouselIndex;
      el.classList.toggle('active', act);
      if (act) el.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
    });
  }

  function renderFilmstrip() {
    const isAr = state.lang === 'ar';
    const strip = $('carousel-filmstrip');
    strip.innerHTML = state.carouselCards.map((c, idx) => `
      <button class="film-card ${idx === state.carouselIndex ? 'active' : ''}" data-idx="${idx}">
        <img src="${escapeHtml(c.image_url)}" alt="${escapeHtml(c.ar)}" loading="lazy" />
        <div class="film-card-caption">
          <div class="film-card-ar" lang="ar">${escapeHtml(c.ar)}</div>
          <div class="film-card-de">${escapeHtml(isAr ? c.position_label_ar : c.de)}</div>
        </div>
      </button>`).join('');
    strip.querySelectorAll('.film-card').forEach((btn) => {
      btn.addEventListener('click', () => { state.carouselIndex = Number(btn.dataset.idx); renderCarouselCard(); });
    });
  }

  function stepCarousel(delta) {
    if (!state.carouselCards.length) return;
    state.carouselIndex = (state.carouselIndex + delta + state.carouselCards.length) % state.carouselCards.length;
    renderCarouselCard();
  }

  function populateCarouselDropdowns() {
    const isAr = state.lang === 'ar';
    $('carousel-letter-select').innerHTML = `<option value="">${t('allLettersOpt')}</option>` +
      state.template.letters.map((l) => `<option value="${l.id}">${l.letter} · ${escapeHtml(isAr ? l.name_ar : l.name_de)}</option>`).join('');
    $('carousel-position-select').innerHTML = `
      <option value="">${t('allPosOpt')}</option>
      <option value="initial">${t('posInitial')}</option>
      <option value="medial">${t('posMedial')}</option>
      <option value="final">${t('posFinal')}</option>`;
    $('carousel-vowel-select').innerHTML = `
      <option value="">${t('allVowelsOpt')}</option>
      <option value="kurz">${t('vowelShort')}</option>
      <option value="lang">${t('vowelLong')}</option>`;
  }

  // Speaking
  function resetSpeakingUI() {
    if (state.recordedAudioUrl) { URL.revokeObjectURL(state.recordedAudioUrl); state.recordedAudioUrl = null; }
    $('btn-play-recording').disabled = true;
    $('speak-feedback').textContent = '';
  }

  async function toggleVoiceRecording() {
    const btn = $('btn-record-voice');
    const label = $('record-btn-label');
    if (state.isRecording && state.mediaRecorder) {
      state.mediaRecorder.stop();
      state.isRecording = false;
      btn.classList.remove('recording');
      label.textContent = t('recordBtn');
      return;
    }
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      $('speak-feedback').textContent = state.lang === 'ar' ? 'الميكروفون غير مدعوم في هذا المتصفح.' : 'Mikrofon wird nicht unterstützt.';
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      state.recordedChunks = [];
      const mr = new MediaRecorder(stream);
      state.mediaRecorder = mr;
      mr.ondataavailable = (e) => { if (e.data.size > 0) state.recordedChunks.push(e.data); };
      mr.onstop = () => {
        stream.getTracks().forEach((tr) => tr.stop());
        state.recordedAudioUrl = URL.createObjectURL(new Blob(state.recordedChunks, { type: 'audio/webm' }));
        $('btn-play-recording').disabled = false;
        $('speak-feedback').textContent = state.lang === 'ar' ? 'تمّ التسجيل! استمع وقارن بنطق الكلمة.' : 'Aufnahme bereit! Spiele sie zum Vergleich ab.';
      };
      mr.start();
      state.isRecording = true;
      btn.classList.add('recording');
      label.textContent = t('stopRecordBtn');
    } catch {
      $('speak-feedback').textContent = state.lang === 'ar' ? 'تعذّر الوصول للميكروفون.' : 'Mikrofonzugriff nicht verfügbar.';
    }
  }

  function runSpeechRecognitionCheck() {
    const card = getCurrentCard();
    if (!card) return;
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      $('speak-feedback').textContent = state.lang === 'ar' ? 'استخدم «سجّل نطقك» للمقارنة.' : 'Nutze „Nachsprechen aufnehmen“ für den Selbstvergleich.';
      return;
    }
    const rec = new SR();
    rec.lang = 'ar-SA';
    $('speak-feedback').textContent = state.lang === 'ar' ? `جاري الاستماع… انطق «${card.ar}»` : `Höre zu… Sprich jetzt „${card.ar}“.`;
    rec.onresult = (ev) => {
      const heard = ev.results[0][0].transcript.trim();
      const targetPlain = (card.ar_plain || card.ar).replace(/[\u064B-\u065F\u0670]/g, '');
      const cleanHeard = heard.replace(/[\u064B-\u065F\u0670]/g, '');
      const ok = cleanHeard.includes(targetPlain) || targetPlain.includes(cleanHeard);
      $('speak-feedback').textContent = ok
        ? (state.lang === 'ar' ? `ممتاز! سُمِع: «${heard}» ✓` : `Stark! Erkannt: „${heard}“ ✓`)
        : (state.lang === 'ar' ? `سُمِع: «${heard}» · المطلوب: «${card.ar}»` : `Erkannt: „${heard}“ · Ziel: „${card.ar}“`);
    };
    rec.start();
  }

  // =========================================================================
  // VIEW 3: WORD PAIRS & GROUPS
  // =========================================================================
  function renderMultiLetterBuilder() {
    const isAr = state.lang === 'ar';
    const grid = $('multi-letter-grid');
    grid.innerHTML = state.template.letters.map((l) => `
      <button class="multi-letter-btn ${state.selectedLetters.has(l.id) ? 'selected' : ''}" data-id="${l.id}">
        <span class="ar" lang="ar">${l.letter}</span>
        <span class="de">${escapeHtml(isAr ? l.name_ar : l.name_de)}</span>
      </button>`).join('');
    grid.querySelectorAll('.multi-letter-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const id = btn.dataset.id;
        if (state.selectedLetters.has(id)) state.selectedLetters.delete(id);
        else state.selectedLetters.add(id);
        btn.classList.toggle('selected');
        updateSelectionBadge();
      });
    });
  }

  function renderWordPairs() {
    const isAr = state.lang === 'ar';
    const grid = $('pairs-grid');
    const pairs = (state.template.word_pairs || []).filter((p) => state.activePairCategory === 'all' || p.category === state.activePairCategory);
    grid.innerHTML = pairs.map((p) => {
      const isSel = state.selectedPairs.has(p.id);
      return `<article class="pair-card ${isSel ? 'selected' : ''}">
        <div class="pair-card-top">
          <span class="pair-badge ${p.category}">${escapeHtml(isAr ? p.category_label_ar : p.category_label_de)}</span>
          <label class="inline-check">
            <input type="checkbox" class="pair-select-cb" data-id="${p.id}" ${isSel ? 'checked' : ''} />
            <span>${t('addForCarousel')}</span>
          </label>
        </div>
        <h3>${escapeHtml(isAr ? p.focus_ar : p.focus_de)}</h3>
        <div class="pair-sides">
          <div class="pair-side-box" data-speak="${escapeHtml(p.a.ar)}">
            <div class="pair-side-ar" lang="ar" dir="rtl">${escapeHtml(p.a.ar)}</div>
            ${isAr ? '' : `<div class="pair-side-latin">${escapeHtml(p.a.latin)}</div>`}
            <div class="pair-side-de">${escapeHtml(isAr ? p.a.hint_ar : p.a.de)}</div>
            <div class="vowel-duration-bar ${p.a.vowel}"></div>
          </div>
          <div class="pair-side-box" data-speak="${escapeHtml(p.b.ar)}">
            <div class="pair-side-ar" lang="ar" dir="rtl">${escapeHtml(p.b.ar)}</div>
            ${isAr ? '' : `<div class="pair-side-latin">${escapeHtml(p.b.latin)}</div>`}
            <div class="pair-side-de">${escapeHtml(isAr ? p.b.hint_ar : p.b.de)}</div>
            <div class="vowel-duration-bar ${p.b.vowel}"></div>
          </div>
        </div>
        <p class="pair-tip">${escapeHtml(isAr ? p.tip_ar : p.tip_de)}</p>
        <div class="pair-actions">
          <button class="btn btn-teal btn-sm btn-compare-pair" data-a="${escapeHtml(p.a.ar)}" data-b="${escapeHtml(p.b.ar)}">${t('comparePairBtn')}</button>
          <span class="muted-small">${(p.letters || []).join(' · ')}</span>
        </div>
      </article>`;
    }).join('');

    grid.querySelectorAll('.pair-side-box').forEach((box) => box.addEventListener('click', () => playArabicAudio(box.dataset.speak)));
    grid.querySelectorAll('.btn-compare-pair').forEach((btn) => {
      btn.addEventListener('click', () => playArabicAudio(btn.dataset.a, '', { onEnd: () => setTimeout(() => playArabicAudio(btn.dataset.b), 350) }));
    });
    grid.querySelectorAll('.pair-select-cb').forEach((cb) => {
      cb.addEventListener('change', () => {
        if (cb.checked) state.selectedPairs.add(cb.dataset.id);
        else state.selectedPairs.delete(cb.dataset.id);
        cb.closest('.pair-card').classList.toggle('selected', cb.checked);
        updateSelectionBadge();
      });
    });
  }

  function updateSelectionBadge() {
    const parts = [];
    if (state.selectedLetters.size) parts.push(`${state.selectedLetters.size} ${state.lang === 'ar' ? 'حروف' : 'Buchst.'}`);
    if (state.selectedPairs.size) parts.push(`${state.selectedPairs.size} ${state.lang === 'ar' ? 'أزواج' : 'Paare'}`);
    $('selection-count').textContent = parts.length ? parts.join(' + ') : t('allShort');
  }

  // =========================================================================
  // VIEW 4: INTERACTIVE QUIZ & PRACTICE
  // =========================================================================
  function shuffle(arr) {
    const copy = arr.slice();
    for (let i = copy.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [copy[i], copy[j]] = [copy[j], copy[i]];
    }
    return copy;
  }

  function getAllWordsFlat() {
    const out = [];
    for (const l of state.template.letters || []) {
      for (const w of l.words || []) out.push({ ...w, letterObj: l });
    }
    return out;
  }

  function generateQuizQuestion() {
    state.quizAnswered = false;
    $('quiz-feedback').textContent = '';
    $('quiz-feedback').className = 'quiz-feedback';
    const isAr = state.lang === 'ar';

    if (state.quizMode === 'audio_image') {
      const allWords = getAllWordsFlat();
      const picked = shuffle(allWords).slice(0, 4);
      const target = picked[Math.floor(Math.random() * picked.length)];
      state.currentQuestion = { type: 'audio_image', target, options: picked };

      $('quiz-prompt-area').innerHTML = `
        <p class="quiz-question-title">${isAr ? 'استمع إلى الكلمة العربية واختر الصورة الصحيحة:' : 'Höre das arabische Wort und wähle das passende Bild:'}</p>
        <div class="quiz-prompt-ar" lang="ar" dir="rtl">${escapeHtml(target.ar)}</div>
        <button class="btn btn-teal" id="btn-quiz-play">${isAr ? 'استمع مرّة أخرى' : 'Wort abspielen'}</button>
      `;
      $('btn-quiz-play').addEventListener('click', () => playArabicAudio(target.ar, target.audio_url));

      $('quiz-options-grid').innerHTML = picked.map((opt) => `
        <button class="quiz-option-btn" data-id="${opt.id}">
          <img class="quiz-opt-img" src="${escapeHtml(opt.image_url)}" alt="${escapeHtml(opt.ar)}" />
          <span class="quiz-opt-sub">${escapeHtml(isAr ? opt.hint_ar : `${opt.de} (${opt.latin})`)}</span>
        </button>`).join('');

      $('quiz-options-grid').querySelectorAll('.quiz-option-btn').forEach((btn) => {
        btn.addEventListener('click', () => handleQuizAnswer(btn, btn.dataset.id === target.id, target.ar));
      });
      playArabicAudio(target.ar, target.audio_url);
      return;
    }

    if (state.quizMode === 'position') {
      const allWords = getAllWordsFlat();
      const target = allWords[Math.floor(Math.random() * allWords.length)];
      state.currentQuestion = { type: 'position', target };
      const opts = [
        { id: 'initial', label: t('posInitial') },
        { id: 'medial', label: t('posMedial') },
        { id: 'final', label: t('posFinal') },
      ];
      $('quiz-prompt-area').innerHTML = `
        <p class="quiz-question-title">${
          isAr
            ? `أين يقع حرف «${target.target_letter}» في هذه الكلمة؟`
            : `Wo steht der Buchstabe „${target.target_letter}“ (${target.letterObj.name_de}) in diesem Wort?`
        }</p>
        <div class="quiz-prompt-ar" lang="ar" dir="rtl">${escapeHtml(target.ar)}</div>
        <button class="btn btn-ghost btn-sm" id="btn-quiz-play">${isAr ? 'استمع للكلمة' : 'Wort anhören'}</button>
      `;
      $('btn-quiz-play').addEventListener('click', () => playArabicAudio(target.ar, target.audio_url));

      $('quiz-options-grid').innerHTML = opts.map((o) => `
        <button class="quiz-option-btn" data-id="${o.id}">
          <span class="quiz-opt-ar">${escapeHtml(o.label)}</span>
        </button>`).join('');

      $('quiz-options-grid').querySelectorAll('.quiz-option-btn').forEach((btn) => {
        btn.addEventListener('click', () => handleQuizAnswer(btn, btn.dataset.id === target.position, target.position_label_de));
      });
      return;
    }

    // Minimal & Vowel Pair Ear Test
    const pairs = state.template.word_pairs || [];
    const pair = pairs[Math.floor(Math.random() * pairs.length)];
    const correctSide = Math.random() < 0.5 ? 'a' : 'b';
    const target = pair[correctSide];
    state.currentQuestion = { type: 'minimal_pair', pair, correctSide };

    $('quiz-prompt-area').innerHTML = `
      <p class="quiz-question-title">${isAr ? 'استمع جيداً — أيّ الكلمتين سمعت؟' : 'Höre genau hin — welches Wort des Paares wurde gesprochen?'}</p>
      <p class="muted-small" style="margin-bottom:0.8rem">${escapeHtml(isAr ? pair.focus_ar : pair.focus_de)}</p>
      <button class="btn btn-teal" id="btn-quiz-play">${isAr ? 'تشغيل الصوت الآن' : 'Wort abspielen'}</button>
    `;
    $('btn-quiz-play').addEventListener('click', () => playArabicAudio(target.ar));

    $('quiz-options-grid').innerHTML = ['a', 'b'].map((sideKey) => {
      const s = pair[sideKey];
      return `<button class="quiz-option-btn" data-id="${sideKey}">
        <span class="quiz-opt-ar" lang="ar" dir="rtl">${escapeHtml(s.ar)}</span>
        <span class="quiz-opt-sub">${escapeHtml(isAr ? s.hint_ar : `${s.latin} · ${s.de}`)}</span>
        <div class="vowel-duration-bar ${s.vowel}"></div>
      </button>`;
    }).join('');

    $('quiz-options-grid').querySelectorAll('.quiz-option-btn').forEach((btn) => {
      btn.addEventListener('click', () => handleQuizAnswer(btn, btn.dataset.id === correctSide, target.ar));
    });
    playArabicAudio(target.ar);
  }

  function handleQuizAnswer(clickedBtn, isCorrect) {
    if (state.quizAnswered) return;
    state.quizAnswered = true;
    state.progress.quiz_total += 1;
    if (isCorrect) state.progress.quiz_correct += 1;
    saveProgress();

    clickedBtn.classList.add(isCorrect ? 'correct' : 'wrong');
    const fb = $('quiz-feedback');
    if (isCorrect) {
      fb.className = 'quiz-feedback ok';
      fb.textContent = state.lang === 'ar' ? 'إجابة صحيحة! أحسنت ✓' : 'Richtig! Sehr gut gemacht ✓';
    } else {
      fb.className = 'quiz-feedback err';
      fb.textContent = state.lang === 'ar' ? 'ليست هذه — استمع مجدداً وانتقل للسؤال التالي.' : 'Knapp daneben — hör es dir noch einmal an!';
      // Highlight correct option
      const correctId = state.currentQuestion.type === 'audio_image'
        ? state.currentQuestion.target.id
        : state.currentQuestion.type === 'position'
        ? state.currentQuestion.target.position
        : state.currentQuestion.correctSide;
      const rightBtn = $('quiz-options-grid').querySelector(`[data-id="${correctId}"]`);
      if (rightBtn) rightBtn.classList.add('correct');
    }
  }

  // =========================================================================
  // VIEW 5: STUDIO
  // =========================================================================
  function populateStudioDropdowns() {
    const isAr = state.lang === 'ar';
    const opts = state.template.letters.map((l) => `<option value="${l.id}">${l.letter} · ${escapeHtml(isAr ? l.name_ar : l.name_de)}</option>`).join('');
    $('studio-letter-select').innerHTML = opts;
    $('new-word-letter').innerHTML = opts;
    updateStudioWordSelect();
  }

  function updateStudioWordSelect() {
    const l = getLetterById($('studio-letter-select').value);
    if (!l) return;
    const isAr = state.lang === 'ar';
    $('studio-word-select').innerHTML = l.words.map((w) => `<option value="${w.id}">${escapeHtml(w.ar)} · ${escapeHtml(isAr ? w.position_label_ar : w.de)}</option>`).join('');
    renderStudioPreview();
  }

  function getSelectedStudioWord() {
    const l = getLetterById($('studio-letter-select').value);
    const w = l ? l.words.find((item) => item.id === $('studio-word-select').value) : null;
    return { letter: l, word: w };
  }

  function renderStudioPreview() {
    const { word } = getSelectedStudioWord();
    if (!word) return;
    const isAr = state.lang === 'ar';
    $('studio-preview-img').src = word.image_url;
    $('studio-preview-ar').textContent = word.ar;
    $('studio-preview-de').textContent = isAr ? `${word.syllables} · ${word.hint_ar}` : `${word.latin} · ${word.de} (${word.position_label_de})`;
    $('studio-preview-stmt').textContent = word.statement_ar;
    $('studio-audio-badges').innerHTML = `
      <span class="info-badge">${isAr ? 'صوت الكلمة' : 'Wort-Audio'}: ${word.audio_url ? '✓' : 'TTS'}</span>
      <span class="info-badge">${isAr ? 'صوت العبارة' : 'Aussage-Audio'}: ${word.statement_audio_url ? '✓' : 'TTS'}</span>
    `;
  }

  async function refreshTemplateFromServer() {
    const resp = await fetch('/api/template');
    state.template = await resp.json();
    applyLanguageUI();
  }

  // =========================================================================
  // Event Wiring
  // =========================================================================
  function bindEvents() {
    document.querySelectorAll('.nav-tab').forEach((btn) => btn.addEventListener('click', () => switchView(btn.dataset.view)));
    $('brand-home').addEventListener('click', () => switchView('articulation'));
    $('btn-lang-de').addEventListener('click', () => { state.lang = 'de'; applyLanguageUI(); });
    $('btn-lang-ar').addEventListener('click', () => { state.lang = 'ar'; applyLanguageUI(); });

    $('btn-play-letter').addEventListener('click', () => playArabicAudio(getLetterById(state.activeLetterId).name_ar));
    $('btn-toggle-master-letter').addEventListener('click', () => {
      const id = state.activeLetterId;
      if (state.progress.mastered_letters.has(id)) state.progress.mastered_letters.delete(id);
      else state.progress.mastered_letters.add(id);
      saveProgress();
      renderLetterRibbon();
      renderArticulationDetail();
    });
    $('btn-practice-letter-carousel').addEventListener('click', async () => {
      await loadCarouselDeck({ letter_ids: [state.activeLetterId] });
      switchView('carousel');
    });
    $('btn-play-all-vowels').addEventListener('click', playAllVowelsSequentially);

    $('btn-carousel-prev').addEventListener('click', () => stepCarousel(-1));
    $('btn-carousel-next').addEventListener('click', () => stepCarousel(1));
    const applyQuick = () => loadCarouselDeck({
      letter_ids: $('carousel-letter-select').value ? [$('carousel-letter-select').value] : [],
      positions: $('carousel-position-select').value ? [$('carousel-position-select').value] : [],
      vowel_types: $('carousel-vowel-select').value ? [$('carousel-vowel-select').value] : [],
    });
    $('carousel-letter-select').addEventListener('change', applyQuick);
    $('carousel-position-select').addEventListener('change', applyQuick);
    $('carousel-vowel-select').addEventListener('change', applyQuick);
    $('btn-reset-carousel-filter').addEventListener('click', () => {
      $('carousel-letter-select').value = '';
      $('carousel-position-select').value = '';
      $('carousel-vowel-select').value = '';
      loadCarouselDeck({});
    });

    $('btn-toggle-master-word').addEventListener('click', () => {
      const c = getCurrentCard();
      if (!c) return;
      if (state.progress.mastered_words.has(c.id)) state.progress.mastered_words.delete(c.id);
      else state.progress.mastered_words.add(c.id);
      saveProgress();
      renderCarouselCard();
    });

    $('btn-play-word').addEventListener('click', () => { const c = getCurrentCard(); if (c) playArabicAudio(c.ar, c.audio_url, { slow: false }); });
    $('btn-play-word-slow').addEventListener('click', () => { const c = getCurrentCard(); if (c) playArabicAudio(c.ar, c.audio_url, { slow: true }); });
    $('btn-play-statement').addEventListener('click', () => { const c = getCurrentCard(); if (c) playArabicAudio(c.statement_ar || c.ar, c.statement_audio_url); });
    $('toggle-highlight-letter').addEventListener('change', (e) => { state.highlightTargetLetter = e.target.checked; renderCarouselCard(); });
    $('btn-toggle-art-drawer').addEventListener('click', () => { $('carousel-art-drawer').hidden = !$('carousel-art-drawer').hidden; });

    const jumpArt = () => {
      const c = getCurrentCard();
      if (c && c.letter_id && c.letter_id !== 'pair') {
        state.activeLetterId = c.letter_id;
        state.activeZoneFilter = 'all';
        renderZoneFilters();
        renderLetterRibbon();
        renderArticulationDetail();
        switchView('articulation');
      }
    };
    $('btn-jump-to-art').addEventListener('click', jumpArt);
    $('carousel-letter-medallion').addEventListener('click', jumpArt);

    $('btn-record-voice').addEventListener('click', toggleVoiceRecording);
    $('btn-play-recording').addEventListener('click', () => { if (state.recordedAudioUrl) new Audio(state.recordedAudioUrl).play(); });
    $('btn-speech-check').addEventListener('click', runSpeechRecognitionCheck);

    $('btn-open-lightbox').addEventListener('click', () => {
      const c = getCurrentCard();
      if (!c) return;
      $('lightbox-img').src = c.image_url;
      $('lightbox-ar').textContent = c.ar;
      $('lightbox-de').textContent = state.lang === 'ar' ? c.hint_ar : `${c.latin} · ${c.de}`;
      $('lightbox-stmt').textContent = c.statement_ar || '';
      $('lightbox-modal').hidden = false;
    });
    $('btn-close-lightbox').addEventListener('click', () => { $('lightbox-modal').hidden = true; });
    $('lightbox-modal').addEventListener('click', (e) => { if (e.target === $('lightbox-modal')) $('lightbox-modal').hidden = true; });

    document.addEventListener('keydown', (e) => {
      if (['INPUT', 'TEXTAREA', 'SELECT'].includes(e.target.tagName)) return;
      if (!$('lightbox-modal').hidden && e.key === 'Escape') { $('lightbox-modal').hidden = true; return; }
      if (state.activeView === 'carousel') {
        if (e.key === 'ArrowRight') stepCarousel(state.lang === 'ar' ? -1 : 1);
        else if (e.key === 'ArrowLeft') stepCarousel(state.lang === 'ar' ? 1 : -1);
        else if (e.key === ' ') { e.preventDefault(); const c = getCurrentCard(); if (c) playArabicAudio(c.ar, c.audio_url); }
      }
    });

    // Pairs & groups
    document.querySelectorAll('.pos-filter-cb').forEach((cb) => cb.addEventListener('change', () => {
      cb.checked ? state.selectedPositions.add(cb.value) : state.selectedPositions.delete(cb.value);
      updateSelectionBadge();
    }));
    document.querySelectorAll('.vowel-filter-cb').forEach((cb) => cb.addEventListener('change', () => {
      cb.checked ? state.selectedVowels.add(cb.value) : state.selectedVowels.delete(cb.value);
      updateSelectionBadge();
    }));
    $('btn-select-group1').addEventListener('click', () => { ['alif', 'ba', 'ta', 'tha'].forEach((id) => state.selectedLetters.add(id)); renderMultiLetterBuilder(); updateSelectionBadge(); });
    $('btn-select-throat').addEventListener('click', () => { state.template.letters.filter((l) => l.zone === 'throat').forEach((l) => state.selectedLetters.add(l.id)); renderMultiLetterBuilder(); updateSelectionBadge(); });
    $('btn-select-emphatic').addEventListener('click', () => { state.template.letters.filter((l) => l.zone === 'emphatic').forEach((l) => state.selectedLetters.add(l.id)); renderMultiLetterBuilder(); updateSelectionBadge(); });
    $('btn-clear-selection').addEventListener('click', () => {
      state.selectedLetters.clear(); state.selectedPairs.clear(); state.selectedPositions.clear(); state.selectedVowels.clear();
      document.querySelectorAll('.pos-filter-cb, .vowel-filter-cb').forEach((cb) => { cb.checked = false; });
      renderMultiLetterBuilder(); renderWordPairs(); updateSelectionBadge();
    });
    $('btn-launch-custom-carousel').addEventListener('click', async () => {
      await loadCarouselDeck({
        letter_ids: Array.from(state.selectedLetters),
        positions: Array.from(state.selectedPositions),
        vowel_types: Array.from(state.selectedVowels),
        pair_ids: Array.from(state.selectedPairs),
      });
      switchView('carousel');
    });
    $('pair-category-tabs').querySelectorAll('.pill-tab').forEach((tab) => {
      tab.addEventListener('click', () => {
        state.activePairCategory = tab.dataset.cat;
        $('pair-category-tabs').querySelectorAll('.pill-tab').forEach((x) => x.classList.toggle('active', x === tab));
        renderWordPairs();
      });
    });

    // Quiz
    $('quiz-mode-bar').querySelectorAll('.pill-tab').forEach((tab) => {
      tab.addEventListener('click', () => {
        state.quizMode = tab.dataset.qmode;
        $('quiz-mode-bar').querySelectorAll('.pill-tab').forEach((x) => x.classList.toggle('active', x === tab));
        generateQuizQuestion();
      });
    });
    $('btn-next-question').addEventListener('click', generateQuizQuestion);

    // Studio
    $('studio-letter-select').addEventListener('change', updateStudioWordSelect);
    $('studio-word-select').addEventListener('change', renderStudioPreview);
    $('btn-upload-image').addEventListener('click', async () => {
      const f = $('input-upload-image').files[0]; if (!f) return;
      const { letter, word } = getSelectedStudioWord();
      const fd = new FormData(); fd.append('file', f);
      const r = await fetch(`/api/media/upload-image/${letter.id}/${word.id}`, { method: 'POST', body: fd });
      if (r.ok) { await refreshTemplateFromServer(); showToast('✓ Bild gespeichert'); }
    });
    $('btn-fetch-image-url').addEventListener('click', async () => {
      const url = $('input-fetch-image-url').value.trim(); if (!url) return;
      const { letter, word } = getSelectedStudioWord();
      const r = await fetch(`/api/media/fetch-url/${letter.id}/${word.id}`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url, media_type: 'image' }),
      });
      if (r.ok) { $('input-fetch-image-url').value = ''; await refreshTemplateFromServer(); showToast('✓ Bild geladen'); }
    });
    $('btn-upload-audio').addEventListener('click', async () => {
      const f = $('input-upload-audio').files[0]; if (!f) return;
      const { letter, word } = getSelectedStudioWord();
      const fd = new FormData(); fd.append('file', f); fd.append('target', $('studio-audio-target').value);
      const r = await fetch(`/api/media/upload-audio/${letter.id}/${word.id}`, { method: 'POST', body: fd });
      if (r.ok) { await refreshTemplateFromServer(); showToast('✓ Audio gespeichert'); }
    });
    $('btn-fetch-audio-url').addEventListener('click', async () => {
      const url = $('input-fetch-audio-url').value.trim(); if (!url) return;
      const { letter, word } = getSelectedStudioWord();
      const media_type = $('studio-audio-target').value === 'statement' ? 'statement_audio' : 'audio';
      const r = await fetch(`/api/media/fetch-url/${letter.id}/${word.id}`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url, media_type }),
      });
      if (r.ok) { $('input-fetch-audio-url').value = ''; await refreshTemplateFromServer(); showToast('✓ Audio geladen'); }
    });
    $('btn-studio-record-audio').addEventListener('click', async () => {
      const btn = $('btn-studio-record-audio');
      if (state.studioRecording && state.studioRecorder) {
        state.studioRecorder.stop(); state.studioRecording = false; btn.classList.remove('recording'); return;
      }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const chunks = [];
        const mr = new MediaRecorder(stream); state.studioRecorder = mr;
        mr.ondataavailable = (e) => { if (e.data.size > 0) chunks.push(e.data); };
        mr.onstop = async () => {
          stream.getTracks().forEach((tr) => tr.stop());
          const { letter, word } = getSelectedStudioWord();
          const fd = new FormData();
          fd.append('file', new Blob(chunks, { type: 'audio/webm' }), `${word.id}.webm`);
          fd.append('target', $('studio-audio-target').value);
          const r = await fetch(`/api/media/upload-audio/${letter.id}/${word.id}`, { method: 'POST', body: fd });
          if (r.ok) { await refreshTemplateFromServer(); showToast('✓ Aufnahme gespeichert'); }
        };
        mr.start(); state.studioRecording = true; btn.classList.add('recording');
      } catch {
        $('studio-media-status').textContent = 'Mikrofon nicht verfügbar.';
      }
    });
    $('btn-studio-generate-tts').addEventListener('click', async () => {
      const { letter, word } = getSelectedStudioWord();
      const r = await fetch(`/api/media/generate-tts/${letter.id}/${word.id}`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target: $('studio-audio-target').value, slow: isSlowMode() }),
      });
      const d = await r.json();
      $('studio-media-status').textContent = d.message;
      if (d.generated) await refreshTemplateFromServer();
    });
    $('form-add-word').addEventListener('submit', async (e) => {
      e.preventDefault();
      const lid = $('new-word-letter').value;
      const r = await fetch(`/api/letters/${lid}/words`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          position: $('new-word-position').value,
          vowel_type: $('new-word-vowel').value,
          ar: $('new-word-ar').value,
          latin: $('new-word-latin').value,
          de: $('new-word-de').value,
          statement_ar: $('new-word-stmt-ar').value,
          statement_latin: $('new-word-stmt-latin').value,
          statement_de: $('new-word-stmt-de').value,
        }),
      });
      if (r.ok) { e.target.reset(); await refreshTemplateFromServer(); await loadCarouselDeck({}); showToast('✓ Wort hinzugefügt'); }
    });
    $('input-import-template').addEventListener('change', async (e) => {
      const f = e.target.files[0]; if (!f) return;
      const fd = new FormData(); fd.append('file', f);
      const r = await fetch('/api/template/import', { method: 'POST', body: fd });
      if (r.ok) { await refreshTemplateFromServer(); await loadCarouselDeck({}); showToast('✓ Template importiert'); }
    });

    // System & ZIP-Update handlers
    $('btn-apply-zip').addEventListener('click', async () => {
      const fileInput = $('input-update-zip');
      const statusEl = $('sys-update-status');
      if (!fileInput.files.length) {
        statusEl.textContent = state.lang === 'ar' ? 'يرجى اختيار ملف ZIP أوّلاً.' : 'Bitte wähle zuerst eine .zip-Datei aus.';
        statusEl.classList.add('error');
        return;
      }
      statusEl.classList.remove('error');
      statusEl.textContent = state.lang === 'ar' ? 'جاري فحص وتثبيت التحديث…' : 'Prüfe & installiere ZIP-Update…';
      const fd = new FormData();
      fd.append('file', fileInput.files[0]);
      const resp = await fetch('/api/system/update-zip', { method: 'POST', body: fd });
      const data = await resp.json();
      if (!resp.ok) {
        statusEl.textContent = data.detail || 'Update fehlgeschlagen.';
        statusEl.classList.add('error');
        return;
      }
      statusEl.textContent = state.lang === 'ar'
        ? `تمّ التحديث بنجاح: v${data.old_version} ← v${data.new_version} (${data.updated_files_count} ملفات · نسخة احتياطية: ${data.backup_file || '-'})`
        : `Update erfolgreich: v${data.old_version} → v${data.new_version} (${data.updated_files_count} Dateien · Backup: ${data.backup_file || '-'})${data.restart_recommended ? ' · Neustart empfohlen' : ''}`;
      await refreshTemplateFromServer();
      await loadCarouselDeck({});
      await loadSystemInfo();
      showToast(`✓ Update v${data.new_version} installiert`);
    });

    $('btn-apply-zip-url').addEventListener('click', async () => {
      const url = $('input-update-zip-url').value.trim();
      const statusEl = $('sys-update-status');
      if (!url) return;
      statusEl.classList.remove('error');
      statusEl.textContent = state.lang === 'ar' ? 'جاري تحميل ملف ZIP…' : 'Lade Update-ZIP herunter…';
      const resp = await fetch('/api/system/update-zip-url', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url }),
      });
      const data = await resp.json();
      if (!resp.ok) {
        statusEl.textContent = data.detail || 'Download fehlgeschlagen.';
        statusEl.classList.add('error');
        return;
      }
      $('input-update-zip-url').value = '';
      statusEl.textContent = `✓ v${data.old_version} → v${data.new_version} (${data.updated_files_count} Dateien)`;
      await refreshTemplateFromServer();
      await loadCarouselDeck({});
      await loadSystemInfo();
      showToast(`✓ Update v${data.new_version} installiert`);
    });
  }

  async function loadSystemInfo() {
    try {
      const resp = await fetch('/api/system/info');
      const info = await resp.json();
      const badge = $('sys-version-badge');
      if (badge) badge.textContent = `v${info.version} · Python ${info.python_version}`;
      const list = $('sys-backup-list');
      if (!list) return;
      const backups = info.backups || [];
      if (!backups.length) {
        list.innerHTML = `<p class="muted-small">${state.lang === 'ar' ? 'لا توجد نسخ احتياطية بعد — تُنشأ تلقائياً قبل كل تحديث.' : 'Noch keine Backups — werden vor jedem ZIP-Update automatisch erstellt.'}</p>`;
        return;
      }
      list.innerHTML = backups.map((b) => `
        <div class="backup-item">
          <div class="backup-meta">
            <span class="backup-name">${escapeHtml(b.filename)}</span>
            <span class="muted-small">v${escapeHtml(b.version || '?')} · ${(b.size_bytes / 1024).toFixed(0)} KB</span>
          </div>
          <button class="btn btn-ghost btn-sm btn-rollback" data-file="${escapeHtml(b.filename)}">
            ${state.lang === 'ar' ? 'استعادة' : 'Wiederherstellen'}
          </button>
        </div>`).join('');
      list.querySelectorAll('.btn-rollback').forEach((btn) => {
        btn.addEventListener('click', async () => {
          const fname = btn.dataset.file;
          const r = await fetch(`/api/system/rollback/${encodeURIComponent(fname)}`, { method: 'POST' });
          const d = await r.json();
          if (r.ok) {
            $('sys-update-status').textContent = `✓ Rollback auf v${d.new_version} (${fname}) abgeschlossen.`;
            await refreshTemplateFromServer();
            await loadCarouselDeck({});
            await loadSystemInfo();
            showToast('✓ Backup wiederhergestellt');
          }
        });
      });
    } catch {
      // ignore
    }
  }

  async function init() {
    if ('speechSynthesis' in window) window.speechSynthesis.onvoiceschanged = () => pickArabicVoice();
    setupTraceCanvas();
    bindEvents();
    await loadProgress();
    await refreshTemplateFromServer();
    await loadCarouselDeck({});
    await loadSystemInfo();
  }

  document.addEventListener('DOMContentLoaded', init);
})();

