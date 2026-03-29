// ─── Sample code ─────────────────────────────────────────────────────────────
const SAMPLE_JAVA = `public class Demo {
    public static int fibonacci(int n) {
        if (n <= 1) {
            return n;
        }
        return fibonacci(n - 1) + fibonacci(n - 2);
    }

    public static void main(String[] args) {
        int[] nums = {1, 2, 3, 4, 5};
        for (int x : nums) {
            System.out.println("fib(" + x + ") = " + fibonacci(x));
        }
    }
}`;

// ─── UI element refs ──────────────────────────────────────────────────────────
const translateBtn = document.getElementById('translateBtn');
const clearBtn     = document.getElementById('clearBtn');
const copyBtn      = document.getElementById('copyBtn');
const downloadBtn  = document.getElementById('downloadBtn');
const sampleBtn    = document.getElementById('sampleBtn');

const errorBanner   = document.getElementById('errorBanner');
const errorPhase    = document.getElementById('errorPhase');
const errorLocation = document.getElementById('errorLocation');
const errorMessage  = document.getElementById('errorMessage');

const statsBar      = document.getElementById('statsBar');
const statTokens    = document.getElementById('statTokens');
const statLinesIn   = document.getElementById('statLinesIn');
const statLinesOut  = document.getElementById('statLinesOut');
const statWarnings  = document.getElementById('statWarnings');
const outputStatus  = document.getElementById('outputStatus');

// ─── Monaco setup ─────────────────────────────────────────────────────────────
let javaEd, pythonEd;

require.config({ paths: { vs: 'https://cdn.jsdelivr.net/npm/monaco-editor@0.44.0/min/vs' } });

require(['vs/editor/editor.main'], () => {
    const DARK_THEME = 'translator-dark';
    monaco.editor.defineTheme(DARK_THEME, {
        base: 'vs-dark',
        inherit: true,
        rules: [
            { token: 'comment',    foreground: '6272a4', fontStyle: 'italic' },
            { token: 'keyword',    foreground: 'ff79c6', fontStyle: 'bold' },
            { token: 'string',     foreground: 'f1fa8c' },
            { token: 'number',     foreground: 'bd93f9' },
            { token: 'type',       foreground: '8be9fd' },
            { token: 'delimiter',  foreground: 'f8f8f2' },
        ],
        colors: {
            'editor.background':           '#111423',
            'editor.foreground':           '#d8defe',
            'editorLineNumber.foreground': '#44486a',
            'editorCursor.foreground':     '#45d6ff',
            'editor.selectionBackground':  '#2a3060',
            'editor.lineHighlightBackground': '#181c30',
        }
    });

    javaEd = monaco.editor.create(document.getElementById('javaEditor'), {
        language:       'java',
        theme:          DARK_THEME,
        automaticLayout: true,
        fontSize:       14,
        fontFamily:     '"JetBrains Mono", "Fira Code", Consolas, monospace',
        fontLigatures:  true,
        minimap:        { enabled: false },
        scrollBeyondLastLine: false,
        padding:        { top: 10, bottom: 10 },
        value:          '',
    });

    pythonEd = monaco.editor.create(document.getElementById('pythonEditor'), {
        language:       'python',
        theme:          DARK_THEME,
        automaticLayout: true,
        fontSize:       14,
        fontFamily:     '"JetBrains Mono", "Fira Code", Consolas, monospace',
        fontLigatures:  true,
        minimap:        { enabled: false },
        readOnly:       true,
        scrollBeyondLastLine: false,
        padding:        { top: 10, bottom: 10 },
        value:          '',
    });

    // Ctrl+Enter in Java editor triggers translation
    javaEd.addCommand(
        monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter,
        translateCode
    );
});

// ─── Error display ────────────────────────────────────────────────────────────
function showError(errData) {
    errorPhase.textContent    = (errData.phase || 'error').toUpperCase();
    errorMessage.textContent  = errData.message || errData.error || 'Translation failed.';

    const line = errData.line;
    const col  = errData.column;
    errorLocation.textContent = line ? `line ${line}${col ? ':' + col : ''}` : '';
    errorBanner.classList.remove('hidden');

    // Draw a squiggly red marker in the Java editor
    if (javaEd && line) {
        const model = javaEd.getModel();
        const endCol = model ? model.getLineMaxColumn(line) : 80;
        monaco.editor.setModelMarkers(model, 'translator', [{
            severity:  monaco.MarkerSeverity.Error,
            message:   errData.message || errData.error,
            startLineNumber: line,
            startColumn:     col || 1,
            endLineNumber:   line,
            endColumn:       endCol,
        }]);
        // Jump to error line
        javaEd.revealLineInCenter(line);
        javaEd.setPosition({ lineNumber: line, column: col || 1 });
    }

    document.querySelector('.editor-card').classList.add('has-error');
}

function clearError() {
    errorBanner.classList.add('hidden');
    document.querySelector('.editor-card').classList.remove('has-error');
    if (javaEd) {
        monaco.editor.setModelMarkers(javaEd.getModel(), 'translator', []);
    }
}

// ─── Stats display ────────────────────────────────────────────────────────────
function showStats(stats) {
    if (!stats) return;
    statTokens.textContent   = stats.token_count   ?? '—';
    statLinesIn.textContent  = stats.input_lines    ?? '—';
    statLinesOut.textContent = stats.output_lines   ?? '—';
    const wc = Array.isArray(stats.semantic_warnings)
        ? stats.semantic_warnings.length
        : (stats.semantic_warnings ?? 0);
    statWarnings.textContent = wc;
    statsBar.classList.remove('hidden');
}

// ─── Flash animation on Python editor ────────────────────────────────────────
function flashOutput() {
    const container = document.getElementById('pythonEditor');
    container.classList.remove('editor-flash');
    void container.offsetWidth;
    container.classList.add('editor-flash');
}

// ─── Core translate function ──────────────────────────────────────────────────
async function translateCode() {
    const javaCode = javaEd ? javaEd.getValue() : '';
    if (!javaCode.trim()) {
        showError({ phase: 'input', message: 'Please paste Java code first.' });
        return;
    }

    clearError();
    translateBtn.disabled   = true;
    translateBtn.textContent = '⏳ Translating…';
    outputStatus.textContent = '';

    try {
        const response = await fetch('/translate', {
            method:  'POST',
            headers: { 'Content-Type': 'application/json' },
            body:    JSON.stringify({ java_code: javaCode }),
        });

        const data = await response.json();

        if (!response.ok || data.error) {
            showError(data.error || data);
            if (pythonEd) pythonEd.setValue('');
            outputStatus.textContent = '✗ Error';
            return;
        }

        // Success
        if (pythonEd) pythonEd.setValue(data.python_code || '');
        flashOutput();
        outputStatus.textContent = '✓ Done';
        showStats(data.stats);

    } catch (err) {
        showError({ phase: 'network', message: err.message });
    } finally {
        translateBtn.disabled   = false;
        translateBtn.textContent = '▶ Translate';
    }
}

// ─── Button handlers ──────────────────────────────────────────────────────────
translateBtn.addEventListener('click', translateCode);

clearBtn.addEventListener('click', () => {
    if (javaEd)   javaEd.setValue('');
    if (pythonEd) pythonEd.setValue('');
    clearError();
    statsBar.classList.add('hidden');
    outputStatus.textContent = '';
});

copyBtn.addEventListener('click', async () => {
    const code = pythonEd ? pythonEd.getValue() : '';
    if (!code.trim()) {
        showError({ phase: 'output', message: 'No Python code to copy.' });
        return;
    }
    try {
        await navigator.clipboard.writeText(code);
        outputStatus.textContent = '✓ Copied';
        setTimeout(() => { outputStatus.textContent = ''; }, 2000);
    } catch {
        showError({ phase: 'output', message: 'Clipboard copy failed. Use Ctrl+A / Ctrl+C.' });
    }
});

downloadBtn.addEventListener('click', () => {
    const code = pythonEd ? pythonEd.getValue() : '';
    if (!code.trim()) {
        showError({ phase: 'output', message: 'No Python code to download.' });
        return;
    }
    const blob = new Blob([code], { type: 'text/plain' });
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement('a');
    a.href     = url;
    a.download = 'output.py';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
});

sampleBtn.addEventListener('click', () => {
    if (javaEd) javaEd.setValue(SAMPLE_JAVA);
    clearError();
    outputStatus.textContent = '';
});

