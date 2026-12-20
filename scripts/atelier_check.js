// Prompt checker shared by the slide deck and the exercise page. Runs in the browser; nothing is sent anywhere.
const CRITERIA = [
  ['شكون أنت', /(^|\s)(أنا|انا|حنا|عندي|عندنا|كنبيع|كنخدم|ديالي|ديالنا)|\b(ana|3ndi|je suis)\b/i],
  ['المهمة', /(كتب|عطيني|وجد|رتب|حسب|ترجم|شرح|قترح|جاوب|لخص|دير|قسم|صلح)|\b(ktb|3tini|écris|rédige)\b/i],
  ['لمن', /(كليان|زبون|زبناء|مورد|للناس|للجيران|للعائلات|للشركة|لشركة|للإدارة|للبنك|خدام)/],
  ['المعلومات', /\d|[:：]\s*\S/],
  ['الممنوع', /(ما ت|بلا |بدون|ممنوع|متزيدش)/],
  ['الشكل', /(سطر|سطور|جدول|لائحة|ميساج|قصير|بالدارجة|بالفرنسية|بالعربية|خطوات|مؤدب|بأدب)/],
  ['سولني', /(سولني|سقسيني|إلا نقص|الا نقص|قول ليا شنو خاصك)/],
];
const DANGERS = [
  ['نمرة التيليفون', /(\+212|\b0)[ .-]?[5-7]([ .-]?\d){8}(?!\d)/],
  ['عنوان إيميل', /[^\s@]+@[^\s@]+\.[a-z]{2,}/i],
  ['رقم البطاقة الوطنية', /\b[A-Z]{1,2}\d{5,7}\b/],
  ['رقم الحساب البنكي', /(?<!\d)(\d[ ]?){23}\d(?!\d)/],
  ['كلمة السر', /(كلمة السر|مودباس|mot de passe)\s*(هي|:|=)/i],
];
function checkPrompt(text) {
  return {
    found: CRITERIA.map(([name, re]) => [name, re.test(text)]),
    dangers: DANGERS.filter(([, re]) => re.test(text)).map(([name]) => name),
  };
}
if (typeof module !== 'undefined') module.exports = { checkPrompt };
