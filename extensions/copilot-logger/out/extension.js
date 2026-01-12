"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    var desc = Object.getOwnPropertyDescriptor(m, k);
    if (!desc || ("get" in desc ? !m.__esModule : desc.writable || desc.configurable)) {
      desc = { enumerable: true, get: function() { return m[k]; } };
    }
    Object.defineProperty(o, k2, desc);
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || function (mod) {
    if (mod && mod.__esModule) return mod;
    var result = {};
    if (mod != null) for (var k in mod) if (k !== "default" && Object.prototype.hasOwnProperty.call(mod, k)) __createBinding(result, mod, k);
    __setModuleDefault(result, mod);
    return result;
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.deactivate = exports.activate = void 0;
const vscode = __importStar(require("vscode"));
function monthDirName(date) {
    return date.toISOString().slice(0, 7); // YYYY-MM
}
function dayFileName(date) {
    return date.toISOString().slice(0, 10) + '.md'; // YYYY-MM-DD.md
}
async function ensureDir(uri) {
    try {
        await vscode.workspace.fs.stat(uri);
    }
    catch (e) {
        await vscode.workspace.fs.createDirectory(uri);
    }
}
function timestampNow() {
    const now = new Date();
    return now.getFullYear().toString()
        + String(now.getMonth() + 1).padStart(2, '0')
        + String(now.getDate()).padStart(2, '0')
        + String(now.getHours()).padStart(2, '0')
        + String(now.getMinutes()).padStart(2, '0')
        + String(now.getSeconds()).padStart(2, '0');
}
function encodeWithBom(text, withBom) {
    const encoder = new TextEncoder();
    const body = encoder.encode(text);
    if (!withBom)
        return body;
    const out = new Uint8Array(3 + body.length);
    out[0] = 0xEF;
    out[1] = 0xBB;
    out[2] = 0xBF;
    out.set(body, 3);
    return out;
}
function activate(context) {
    async function appendLogEntry(base, text) {
        const now = new Date();
        const month = monthDirName(now);
        const day = dayFileName(now);
        const monthUri = vscode.Uri.joinPath(base, '.specstory', month);
        await ensureDir(monthUri);
        const fileUri = vscode.Uri.joinPath(monthUri, day);
        const header = `### ${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')} ${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}:${String(now.getSeconds()).padStart(2, '0')}\n`;
        const entry = `${header}**메시지:** ${text}\n\n---\n\n`;
        const data = encodeWithBom(entry, true);
        try {
            const stat = await vscode.workspace.fs.stat(fileUri);
            const existing = await vscode.workspace.fs.readFile(fileUri);
            try {
                const bakUri = fileUri.with({ path: fileUri.path + '.bak-' + timestampNow() });
                await vscode.workspace.fs.writeFile(bakUri, existing);
            }
            catch (bakErr) {
                console.error('Failed to create backup:', bakErr);
            }
            const combined = new Uint8Array(existing.length + data.length);
            combined.set(existing, 0);
            combined.set(data, existing.length);
            await vscode.workspace.fs.writeFile(fileUri, combined);
        }
        catch (e) {
            // create
            await vscode.workspace.fs.writeFile(fileUri, data);
        }
    }
    async function appendQnA(base, question, answer, context) {
        const now = new Date();
        const month = monthDirName(now);
        const day = dayFileName(now);
        const monthUri = vscode.Uri.joinPath(base, '.specstory', month);
        await ensureDir(monthUri);
        const fileUri = vscode.Uri.joinPath(monthUri, day);
        const header = `### ${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')} ${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}:${String(now.getSeconds()).padStart(2, '0')}\n`;
        let entry = header;
        entry += `**질문:** ${question}\n\n`;
        entry += `**응답:** ${answer}\n\n`;
        if (context && context.trim() !== '') {
            entry += `**컨텍스트:** ${context}\n\n`;
        }
        entry += '---\n\n';
        const data = encodeWithBom(entry, true);
        try {
            const stat = await vscode.workspace.fs.stat(fileUri);
            const existing = await vscode.workspace.fs.readFile(fileUri);
            try {
                const bakUri = fileUri.with({ path: fileUri.path + '.bak-' + timestampNow() });
                await vscode.workspace.fs.writeFile(bakUri, existing);
            }
            catch (bakErr) {
                console.error('Failed to create backup:', bakErr);
            }
            const combined = new Uint8Array(existing.length + data.length);
            combined.set(existing, 0);
            combined.set(data, existing.length);
            await vscode.workspace.fs.writeFile(fileUri, combined);
        }
        catch (e) {
            // create
            await vscode.workspace.fs.writeFile(fileUri, data);
        }
    }
    const startSession = vscode.commands.registerCommand('copilotLogger.startSession', async () => {
        const folders = vscode.workspace.workspaceFolders;
        if (!folders || folders.length === 0) {
            vscode.window.showErrorMessage('Workspace folder required to write logs. Open a folder first.');
            return;
        }
        const base = folders[0].uri;
        vscode.window.showInformationMessage('Copilot Logger session started. Enter to submit, Esc to stop.');
        while (true) {
            const question = await vscode.window.showInputBox({ prompt: '질문을 입력하세요 (Enter = 제출, Esc = 종료)', placeHolder: '질문을 입력하세요' });
            if (question === undefined)
                break; // cancelled
            // Ask for assistant response (paste 또는 입력)
            const answer = await vscode.window.showInputBox({ prompt: '응답을 붙여넣거나 입력하세요 (Enter = 제출, Esc = 취소 저장)', placeHolder: '도우미의 응답을 붙여넣고 Enter' });
            if (answer === undefined) {
                vscode.window.showInformationMessage('응답이 입력되지 않아 질문을 저장하지 않습니다. 계속하려면 새로운 질문을 입력하세요.');
                continue;
            }
            // Optional: ask for context
            const context = await vscode.window.showInputBox({ prompt: '컨텍스트(파일 경로 등)를 입력하려면 여기 입력, 없으면 Enter', placeHolder: '파일: src/foo.abap (선택)' });
            try {
                await appendQnA(base, question, answer, context || '');
                vscode.window.showInformationMessage('질문/응답이 오늘자 SpecStory에 저장되었습니다.');
            }
            catch (err) {
                vscode.window.showErrorMessage('Failed to write Q&A: ' + String(err));
            }
        }
    });
    const openToday = vscode.commands.registerCommand('copilotLogger.openToday', async () => {
        const folders = vscode.workspace.workspaceFolders;
        if (!folders || folders.length === 0) {
            vscode.window.showErrorMessage('Workspace folder required.');
            return;
        }
        const base = folders[0].uri;
        const now = new Date();
        const month = monthDirName(now);
        const day = dayFileName(now);
        const fileUri = vscode.Uri.joinPath(base, '.specstory', month, day);
        try {
            const doc = await vscode.workspace.openTextDocument(fileUri);
            await vscode.window.showTextDocument(doc, { preview: false });
        }
        catch (e) {
            vscode.window.showErrorMessage('Today\'s log does not exist yet.');
        }
    });
    const saveSelection = vscode.commands.registerCommand('copilotLogger.saveSelection', async () => {
        const folders = vscode.workspace.workspaceFolders;
        if (!folders || folders.length === 0) {
            vscode.window.showErrorMessage('Workspace folder required to write logs. Open a folder first.');
            return;
        }
        const base = folders[0].uri;
        const editor = vscode.window.activeTextEditor;
        if (!editor) {
            vscode.window.showErrorMessage('No active editor to take selection from.');
            return;
        }
        const sel = editor.selection;
        const text = sel && !sel.isEmpty ? editor.document.getText(sel) : editor.document.getText();
        if (!text || text.trim() === '') {
            vscode.window.showInformationMessage('Selection/document empty — nothing to save.');
            return;
        }
        await appendLogEntry(base, text.trim());
        vscode.window.showInformationMessage('Saved selection to today\'s SpecStory.');
    });
    const saveClipboard = vscode.commands.registerCommand('copilotLogger.saveClipboard', async () => {
        const folders = vscode.workspace.workspaceFolders;
        if (!folders || folders.length === 0) {
            vscode.window.showErrorMessage('Workspace folder required to write logs. Open a folder first.');
            return;
        }
        const base = folders[0].uri;
        const text = await vscode.env.clipboard.readText();
        if (!text || text.trim() === '') {
            vscode.window.showInformationMessage('Clipboard empty — nothing to save.');
            return;
        }
        await appendLogEntry(base, text.trim());
        vscode.window.showInformationMessage('Saved clipboard to today\'s SpecStory.');
    });
    context.subscriptions.push(startSession, openToday, saveSelection, saveClipboard);
}
exports.activate = activate;
function deactivate() { }
exports.deactivate = deactivate;
//# sourceMappingURL=extension.js.map