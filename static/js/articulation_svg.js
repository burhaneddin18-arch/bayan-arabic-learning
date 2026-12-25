/**
 * Bilingual (DE + AR) anatomical sagittal vocal-tract SVG renderer for Arabic Makharij al-Huruf.
 */

window.renderVocalTractSVG = function renderVocalTractSVG(zoneId, letterChar, lang = 'de') {
  const isAr = lang === 'ar';
  const ZONES = {
    lips: {
      cx: 96, cy: 174, r: 22, color: '#0F766E',
      label_de: 'Lippen', label_ar: 'الشَّفَتَان',
      airPath: 'M 238 260 Q 225 182 162 174 L 78 174',
    },
    tongue_tip: {
      cx: 132, cy: 158, r: 22, color: '#1D4ED8',
      label_de: 'Zungenspitze & Zähne', label_ar: 'طَرَفُ اللِّسَانِ وَالأَسْنَانُ',
      airPath: 'M 238 260 Q 225 178 158 158 L 90 165',
    },
    emphatic: {
      cx: 186, cy: 146, r: 28, color: '#9A3412',
      label_de: 'Emphase · Zungenrücken', label_ar: 'الإِطْبَاقُ وَالتَّفْخِيمُ',
      airPath: 'M 238 260 Q 226 172 184 146 Q 145 148 92 168',
    },
    palate: {
      cx: 188, cy: 132, r: 24, color: '#3F6212',
      label_de: 'Gaumen & Zungenrücken', label_ar: 'الحَنَكُ وَوَسَطُ اللِّسَانِ',
      airPath: 'M 238 260 Q 228 165 188 134 Q 142 145 92 168',
    },
    throat: {
      cx: 235, cy: 215, r: 26, color: '#B45309',
      label_de: 'Rachen & Kehle', label_ar: 'الحَلْقُ وَالحَنْجَرَةُ',
      airPath: 'M 238 268 Q 236 218 225 176 Q 178 156 96 172',
    },
  };

  const z = ZONES[zoneId] || ZONES.throat;
  const zLabel = isAr ? z.label_ar : z.label_de;
  const L = isAr
    ? { lips: 'الشَّفَتَان', nose: 'الخَيْشُوم', palate: 'الحَنَك', tongue: 'اللِّسَان', throat: 'الحَلْق', larynx: 'الحَنْجَرَة', font: 'Cairo, sans-serif' }
    : { lips: 'Lippen', nose: 'Nasenraum', palate: 'Gaumen', tongue: 'Zunge', throat: 'Rachen', larynx: 'Kehle', font: 'Plus Jakarta Sans, sans-serif' };

  return `
  <svg viewBox="0 0 380 285" direction="ltr" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${zLabel}">
    <defs>
      <radialGradient id="spotGlow" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="${z.color}" stop-opacity="0.48"/>
        <stop offset="100%" stop-color="${z.color}" stop-opacity="0"/>
      </radialGradient>
    </defs>

    <rect x="0" y="0" width="380" height="285" rx="16" fill="#FFFDF9"/>

    <path d="M 148 34 C 112 46, 98 76, 96 102 L 72 138 C 68 146, 74 152, 86 152 L 94 154 C 86 162, 86 172, 94 176 C 86 182, 88 192, 98 196 C 96 209, 102 224, 118 230 L 142 234 L 150 272 L 292 272 L 292 132 C 292 68, 232 26, 148 34 Z"
          fill="#F4EDE2" stroke="#C8B9A4" stroke-width="2.2"/>
    <path d="M 102 128 C 134 106, 188 98, 224 118 C 234 124, 236 136, 224 138 C 186 126, 140 132, 106 142 Z"
          fill="#EAE0D1" stroke="#C8B9A4" stroke-width="1.4"/>
    <path d="M 116 154 C 145 132, 198 128, 226 150 C 234 156, 238 168, 236 180"
          fill="none" stroke="#8C7B68" stroke-width="3.2" stroke-linecap="round"/>
    <rect x="108" y="154" width="9" height="14" rx="3" fill="#FFFDF9" stroke="#8C7B68" stroke-width="1.6"/>
    <rect x="109" y="180" width="9" height="13" rx="3" fill="#FFFDF9" stroke="#8C7B68" stroke-width="1.6"/>
    <path d="M 117 156 C 150 136, 198 132, 226 152 C 242 164, 248 190, 248 268 L 218 268 C 218 222, 214 198, 198 190 L 118 190 Z"
          fill="#FBF7F0"/>
    <path d="${
      zoneId === 'emphatic' || zoneId === 'palate'
        ? 'M 122 186 C 142 176, 166 152, 198 158 C 216 162, 222 190, 218 216 C 194 220, 152 216, 124 204 Z'
        : zoneId === 'tongue_tip'
        ? 'M 118 168 C 142 164, 174 168, 202 180 C 216 186, 220 204, 216 220 C 190 222, 148 216, 122 202 Z'
        : 'M 122 186 C 148 174, 180 172, 204 184 C 218 192, 220 206, 216 220 C 190 222, 148 216, 124 204 Z'
    }" fill="#E5B9A8" stroke="#B67863" stroke-width="2"/>

    <path d="${z.airPath}" fill="none" stroke="${z.color}" stroke-width="2.6" stroke-dasharray="5 5" opacity="0.85"/>
    <circle cx="${z.cx}" cy="${z.cy}" r="${z.r + 12}" fill="url(#spotGlow)"/>
    <circle cx="${z.cx}" cy="${z.cy}" r="${z.r * 0.45}" fill="${z.color}" opacity="0.92"/>
    <circle cx="${z.cx}" cy="${z.cy}" r="${z.r * 0.78}" fill="none" stroke="${z.color}" stroke-width="2" opacity="0.7">
      <animate attributeName="r" values="${z.r * 0.5};${z.r * 1.15};${z.r * 0.5}" dur="2.1s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.8;0.15;0.8" dur="2.1s" repeatCount="indefinite"/>
    </circle>

    <g font-family="${L.font}" font-size="11" fill="#44403C" font-weight="700">
      <text x="56" y="178" text-anchor="end">${L.lips}</text>
      <line x1="61" y1="174" x2="86" y2="174" stroke="#C8B9A4" stroke-width="1.1"/>
      <text x="68" y="114" text-anchor="end">${L.nose}</text>
      <line x1="73" y1="112" x2="112" y2="124" stroke="#C8B9A4" stroke-width="1.1"/>
      <text x="304" y="118" text-anchor="start">${L.palate}</text>
      <line x1="298" y1="116" x2="210" y2="134" stroke="#C8B9A4" stroke-width="1.1"/>
      <text x="304" y="178" text-anchor="start">${L.tongue}</text>
      <line x1="298" y1="176" x2="212" y2="182" stroke="#C8B9A4" stroke-width="1.1"/>
      <text x="304" y="222" text-anchor="start">${L.throat}</text>
      <line x1="298" y1="218" x2="245" y2="216" stroke="#C8B9A4" stroke-width="1.1"/>
      <text x="304" y="262" text-anchor="start">${L.larynx}</text>
      <line x1="298" y1="258" x2="246" y2="254" stroke="#C8B9A4" stroke-width="1.1"/>
    </g>

    ${
      isAr
        ? `<g transform="translate(362, 16)"><circle cx="-6" cy="4" r="5.5" fill="${z.color}"/><text x="-18" y="8" text-anchor="end" font-family="Cairo, sans-serif" font-size="12" font-weight="700" fill="${z.color}">${zLabel}</text></g>`
        : `<g transform="translate(14, 16)"><circle cx="6" cy="4" r="5.5" fill="${z.color}"/><text x="18" y="8" text-anchor="start" font-family="Plus Jakarta Sans, sans-serif" font-size="11.5" font-weight="700" fill="${z.color}">${zLabel}</text></g>`
    }

    <text x="${isAr ? 24 : 356}" y="48" text-anchor="${isAr ? 'start' : 'end'}" font-family="Amiri, serif" font-size="36" font-weight="700" fill="${z.color}" opacity="0.22">${letterChar || ''}</text>
  </svg>`;
};
