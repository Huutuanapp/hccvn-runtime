# GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
/**
 * HCCVN-AI Internal Documentation PDF Exporter
 * Converts INTERNAL_USER_GUIDE.md to professional PDF
 * Vietnamese government style with cover, TOC, headers, footers
 */

const fs = require('fs').promises;
const path = require('path');
const { chromium } = require('playwright');

// Configuration
const CONFIG = {
  markdownPath: path.join(__dirname, '../docs/INTERNAL_USER_GUIDE.md'),
  outputPath: path.join(__dirname, '../docs/export/internal_user_guide.pdf'),
  tempHtmlPath: path.join(__dirname, '../docs/export/temp_export.html'),
};

// Vietnamese government color scheme
const COLORS = {
  primary: '#1e40af',      // Deep blue
  secondary: '#dc2626',    // Vietnamese red
  background: '#ffffff',
  text: '#1f2937',
  border: '#d1d5db',
  header: '#f3f4f6',
};

/**
 * Convert Markdown to HTML with Vietnamese government styling
 */
function markdownToHtml(markdown) {
  let html = markdown;

  // Remove front matter if exists
  html = html.replace(/^---[\s\S]*?---\n/, '');

  // Headers
  html = html.replace(/^# (.*$)/gm, '<h1>$1</h1>');
  html = html.replace(/^## (.*$)/gm, '<h2>$1</h2>');
  html = html.replace(/^### (.*$)/gm, '<h3>$1</h3>');
  html = html.replace(/^#### (.*$)/gm, '<h4>$1</h4>');

  // Bold and italic
  html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
  html = html.replace(/\*(.*?)\*/g, '<em>$1</em>');

  // Code blocks
  html = html.replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>');
  html = html.replace(/`([^`]+)`/g, '<code>$1</code>');

  // Tables
  html = html.replace(/\n\|(.*)\|\n\|([-:\s|]+)\|\n/g, (match, header, separator) => {
    const headers = header.split('|').map(h => h.trim()).filter(Boolean);
    return `\n<table>\n<thead>\n<tr>${headers.map(h => `<th>${h}</th>`).join('')}</tr>\n</thead>\n<tbody>\n`;
  });
  html = html.replace(/\n\|(.*)\|\n(?!\|)/g, (match, row) => {
    const cells = row.split('|').map(c => c.trim()).filter(Boolean);
    return `<tr>${cells.map(c => `<td>${c}</td>`).join('')}</tr>\n</tbody>\n</table>\n`;
  });
  html = html.replace(/\n\|(.*)\|\n/g, (match, row) => {
    const cells = row.split('|').map(c => c.trim()).filter(Boolean);
    return `<tr>${cells.map(c => `<td>${c}</td>`).join('')}</tr>\n`;
  });

  // Lists
  html = html.replace(/^\- (.*$)/gm, '<li>$1</li>');
  html = html.replace(/^(\d+)\. (.*$)/gm, '<li>$2</li>');
  html = html.replace(/(<li>.*<\/li>\n)+/g, '<ul>$&</ul>');

  // Blockquotes
  html = html.replace(/^> (.*$)/gm, '<blockquote>$1</blockquote>');

  // Links
  html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2">$1</a>');

  // Horizontal rules
  html = html.replace(/^---$/gm, '<hr>');

  // Checkboxes
  html = html.replace(/□/g, '☐');
  html = html.replace(/✅/g, '✓');
  html = html.replace(/❌/g, '✗');
  html = html.replace(/⚠️/g, '⚠');

  // Paragraphs
  html = html.split('\n\n').map(para => {
    para = para.trim();
    if (para && !para.startsWith('<') && !para.match(/^[-*+] /)) {
      return `<p>${para}</p>`;
    }
    return para;
  }).join('\n');

  return html;
}

/**
 * Generate cover page HTML
 */
function generateCoverPage() {
  return `
    <div class="cover-page">
      <div class="cover-logo">
        <div class="logo-circle">
          <span class="logo-text">HCCVN</span>
        </div>
      </div>
      <h1 class="cover-title">TÀI LIỆU HƯỚNG DẪN SỬ DỤNG<br>HỆ THỐNG HCCVN-AI</h1>
      <div class="cover-subtitle">Tài liệu nội bộ – Dành cho cán bộ công chức</div>
      <div class="cover-info">
        <p><strong>Đơn vị phát hành:</strong> Hệ thống Hành chính công Việt Nam</p>
        <p><strong>Phiên bản:</strong> 1.0</p>
        <p><strong>Ngày ban hành:</strong> 02/01/2026</p>
        <p><strong>Mức độ bảo mật:</strong> Nội bộ</p>
      </div>
      <div class="cover-footer">
        <p class="warning-text">⚠ LƯU HÀNH NỘI BỘ</p>
        <p>Không được phép sao chép hoặc phân phối ra bên ngoài</p>
      </div>
    </div>
    <div class="page-break"></div>
  `;
}

/**
 * Generate CSS styles
 */
function generateStyles() {
  return `
    <style>
      @page {
        size: A4;
        margin: 2.5cm 2cm 2.5cm 2cm;
      }

      * {
        box-sizing: border-box;
      }

      body {
        font-family: 'Times New Roman', 'DejaVu Serif', serif;
        font-size: 12pt;
        line-height: 1.6;
        color: ${COLORS.text};
        background: ${COLORS.background};
        margin: 0;
        padding: 0;
      }

      /* Cover Page */
      .cover-page {
        height: 100vh;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        padding: 40px;
        page-break-after: always;
      }

      .cover-logo {
        margin-bottom: 40px;
      }

      .logo-circle {
        width: 120px;
        height: 120px;
        border-radius: 50%;
        background: linear-gradient(135deg, ${COLORS.primary}, ${COLORS.secondary});
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
      }

      .logo-text {
        color: white;
        font-size: 28pt;
        font-weight: bold;
        letter-spacing: 2px;
      }

      .cover-title {
        font-size: 28pt;
        font-weight: bold;
        color: ${COLORS.primary};
        margin: 20px 0;
        line-height: 1.3;
        text-transform: uppercase;
      }

      .cover-subtitle {
        font-size: 16pt;
        color: ${COLORS.secondary};
        font-weight: bold;
        margin: 20px 0 40px 0;
        padding: 10px 30px;
        border-top: 2px solid ${COLORS.border};
        border-bottom: 2px solid ${COLORS.border};
      }

      .cover-info {
        margin: 40px 0;
        text-align: left;
        max-width: 500px;
      }

      .cover-info p {
        margin: 10px 0;
        font-size: 13pt;
        line-height: 1.8;
      }

      .cover-footer {
        margin-top: 60px;
        padding-top: 30px;
        border-top: 3px double ${COLORS.secondary};
      }

      .warning-text {
        color: ${COLORS.secondary};
        font-size: 16pt;
        font-weight: bold;
        margin-bottom: 10px;
      }

      /* Headers */
      h1 {
        font-size: 20pt;
        font-weight: bold;
        color: ${COLORS.primary};
        margin: 30px 0 20px 0;
        padding-bottom: 10px;
        border-bottom: 3px solid ${COLORS.primary};
        page-break-after: avoid;
      }

      h2 {
        font-size: 16pt;
        font-weight: bold;
        color: ${COLORS.primary};
        margin: 25px 0 15px 0;
        padding-left: 10px;
        border-left: 4px solid ${COLORS.primary};
        page-break-after: avoid;
      }

      h3 {
        font-size: 14pt;
        font-weight: bold;
        color: ${COLORS.text};
        margin: 20px 0 12px 0;
        page-break-after: avoid;
      }

      h4 {
        font-size: 12pt;
        font-weight: bold;
        color: ${COLORS.text};
        margin: 15px 0 10px 0;
        page-break-after: avoid;
      }

      /* Paragraphs */
      p {
        margin: 8px 0;
        text-align: justify;
      }

      /* Lists */
      ul, ol {
        margin: 10px 0;
        padding-left: 30px;
      }

      li {
        margin: 5px 0;
        line-height: 1.6;
      }

      /* Tables */
      table {
        width: 100%;
        border-collapse: collapse;
        margin: 15px 0;
        font-size: 11pt;
        page-break-inside: avoid;
      }

      th {
        background: ${COLORS.primary};
        color: white;
        padding: 10px;
        text-align: left;
        font-weight: bold;
        border: 1px solid ${COLORS.border};
      }

      td {
        padding: 8px 10px;
        border: 1px solid ${COLORS.border};
      }

      tr:nth-child(even) {
        background: ${COLORS.header};
      }

      /* Code blocks */
      pre {
        background: #f8f9fa;
        border: 1px solid ${COLORS.border};
        border-left: 4px solid ${COLORS.primary};
        padding: 15px;
        margin: 15px 0;
        overflow-x: auto;
        font-size: 10pt;
        line-height: 1.4;
        page-break-inside: avoid;
      }

      code {
        background: #f1f3f5;
        padding: 2px 6px;
        border-radius: 3px;
        font-family: 'Courier New', monospace;
        font-size: 10pt;
      }

      pre code {
        background: transparent;
        padding: 0;
      }

      /* Blockquotes */
      blockquote {
        background: #fffbea;
        border-left: 4px solid #f59e0b;
        padding: 15px 20px;
        margin: 15px 0;
        font-style: italic;
        page-break-inside: avoid;
      }

      /* Strong emphasis */
      strong {
        font-weight: bold;
        color: ${COLORS.primary};
      }

      /* Links */
      a {
        color: ${COLORS.primary};
        text-decoration: none;
        border-bottom: 1px dotted ${COLORS.primary};
      }

      /* Horizontal rules */
      hr {
        border: none;
        border-top: 2px solid ${COLORS.border};
        margin: 30px 0;
      }

      /* Page breaks */
      .page-break {
        page-break-after: always;
      }

      /* Avoid breaks */
      .avoid-break {
        page-break-inside: avoid;
      }

      /* Warning boxes */
      p:contains("⚠"), p:contains("LƯU Ý"), p:contains("QUAN TRỌNG") {
        background: #fef3c7;
        border-left: 4px solid #f59e0b;
        padding: 12px 15px;
        margin: 15px 0;
        font-weight: bold;
      }

      /* Footer styling */
      .document-footer {
        text-align: center;
        font-size: 10pt;
        color: #6b7280;
        margin-top: 40px;
        padding-top: 20px;
        border-top: 2px solid ${COLORS.border};
      }
    </style>
  `;
}

/**
 * Generate complete HTML document
 */
async function generateHtmlDocument() {
  console.log('📖 Reading markdown file...');
  const markdown = await fs.readFile(CONFIG.markdownPath, 'utf-8');

  console.log('🔄 Converting markdown to HTML...');
  const contentHtml = markdownToHtml(markdown);

  const fullHtml = `
<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HCCVN-AI - Tài liệu nội bộ</title>
  ${generateStyles()}
</head>
<body>
  ${generateCoverPage()}
  <div class="content">
    ${contentHtml}
  </div>
  <div class="document-footer">
    <p><strong>© 2026 Hệ thống Hành chính công Việt Nam. Bảo lưu mọi quyền.</strong></p>
    <p>Tài liệu nội bộ - Không được phép sao chép hoặc phân phối ra bên ngoài</p>
  </div>
</body>
</html>
  `;

  console.log('💾 Saving temporary HTML file...');
  await fs.writeFile(CONFIG.tempHtmlPath, fullHtml, 'utf-8');

  return CONFIG.tempHtmlPath;
}

/**
 * Generate PDF using Playwright
 */
async function generatePdf(htmlPath) {
  console.log('🚀 Launching Chromium browser...');
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();

  console.log('📄 Loading HTML content...');
  await page.goto(`file://${htmlPath}`, { waitUntil: 'networkidle' });

  // Wait for content to render
  await page.waitForTimeout(1000);

  console.log('🖨️  Generating PDF...');
  await page.pdf({
    path: CONFIG.outputPath,
    format: 'A4',
    printBackground: true,
    margin: {
      top: '2.5cm',
      right: '2cm',
      bottom: '2.5cm',
      left: '2cm',
    },
    displayHeaderFooter: true,
    headerTemplate: `
      <div style="width: 100%; font-size: 9pt; padding: 0 20px; color: #6b7280; border-bottom: 1px solid #d1d5db;">
        <div style="display: flex; justify-content: space-between; padding: 10px 0;">
          <span style="font-weight: bold;">HCCVN-AI – Tài liệu nội bộ</span>
          <span>Phiên bản 1.0 – 02/01/2026</span>
        </div>
      </div>
    `,
    footerTemplate: `
      <div style="width: 100%; font-size: 9pt; padding: 0 20px; color: #6b7280; border-top: 1px solid #d1d5db;">
        <div style="display: flex; justify-content: space-between; padding: 10px 0;">
          <span style="font-style: italic;">Lưu hành nội bộ – Không phát hành ra ngoài</span>
          <span>Trang <span class="pageNumber"></span> / <span class="totalPages"></span></span>
        </div>
      </div>
    `,
    preferCSSPageSize: false,
  });

  console.log('🧹 Cleaning up...');
  await browser.close();

  // Clean up temp HTML file
  try {
    await fs.unlink(CONFIG.tempHtmlPath);
  } catch (err) {
    // Ignore if file doesn't exist
  }
}

/**
 * Main execution
 */
async function main() {
  console.log('╔════════════════════════════════════════════════════════════╗');
  console.log('║  HCCVN-AI Internal Documentation PDF Exporter             ║');
  console.log('║  Converting Vietnamese User Guide to Professional PDF     ║');
  console.log('╚════════════════════════════════════════════════════════════╝\n');

  try {
    // Generate HTML
    const htmlPath = await generateHtmlDocument();

    // Generate PDF
    await generatePdf(htmlPath);

    console.log('\n✅ SUCCESS!');
    console.log(`📦 PDF generated: ${CONFIG.outputPath}`);
    console.log(`📊 File size: ${(await fs.stat(CONFIG.outputPath)).size / 1024 / 1024} MB`);
    console.log('\n✨ Professional PDF with:');
    console.log('   • Vietnamese government styling');
    console.log('   • Cover page with logo');
    console.log('   • Headers and footers');
    console.log('   • Page numbers');
    console.log('   • Internal distribution watermark');
    console.log('\n🎉 Ready for internal distribution!\n');
  } catch (error) {
    console.error('\n❌ ERROR:', error.message);
    console.error(error.stack);
    process.exit(1);
  }
}

// Execute
main();
