"""Shared DOM privacy rules for translation and explicitly requested collection."""

import json


SOURCES = (
    "text", "placeholder", "title", "aria-label", "alt", "data-tooltip-content",
    "aria-description", "aria-placeholder",
)
STATIC_LABELS = {
    "new-conversation-button": ["New Conversation"],
    "history-button": ["Conversation History"],
    "conversation-rename-menu-item": ["Rename"],
    "conversation-pin-menu-item": ["Pin", "Unpin"],
    "conversation-mark-read-menu-item": ["Mark Read", "Mark Unread"],
    "conversation-restore-menu-item": ["Restore"],
    "conversation-delete-menu-item": ["Delete", "Delete Permanently"],
    "conversation-share-menu-item": ["Share"],
    "conversation-stop-menu-item": ["Stop"],
    "conversation-archive-menu-item": ["Archive"],
}


def build_policy_js():
    """Return a local expression; it neither reads page content nor changes globals."""
    return r"""(() => {
        const sources = SOURCES;
        const attributes = sources.filter(name => name !== 'text');
        const boundaryAttributes = ['class', 'role', 'contenteditable', 'hidden', 'aria-hidden', 'inert',
            'id', 'aria-describedby', 'data-tooltip-id',
            'data-testid', 'data-section-id', 'data-quotable', 'data-quotable-inline', 'data-lexical-editor',
            'data-project-name', 'data-project-label', 'data-title'];
        const staticLabels = STATIC_LABELS;
        const hardTags = new Set(['SCRIPT', 'STYLE', 'CODE', 'PRE', 'SVG', 'CANVAS', 'SYMBOL',
            'PATH', 'MATH', 'KBD', 'IFRAME', 'OBJECT', 'EMBED']);
        const softTags = new Set(['INPUT', 'TEXTAREA', 'SELECT', 'OPTION']);
        const classFragments = ['code-view', 'editor-container', 'monaco-editor', 'suggest-widget',
            'output-view', 'debug-console', 'artifact-container', 'code-block', 'diff-view',
            'input-area', 'chat-input'];
        const classTokens = new Set(['terminal', 'xterm', 'preview', 'agy-user-bubble', 'compact-tooltip',
            'file-viewer-root']);
        const hardTestIds = new Set(['user-input-step', 'user-message-content', 'user-message-bubble', 'input-attachment',
            'user-message-document-chip', 'project-header', 'project-selector-item', 'project-selector-trigger',
            'conversation-group-header', 'section-header', 'breadcrumb-segment', 'side-question-origin',
            'side-question-tab-header-name',
            'side-question-tab-header-title', 'subagent-tab-header-title', 'subagent-node',
            'conversation-navigator-card', 'conversation-navigator-group-card-header',
            'conversation-navigator-group', 'settings-nav-item-Account',
            // 2.32.1 bundle 核验：这些位置渲染用户文本、转写、文件名或主机名。
            // 标记只保护对应内容，下载工具栏、任务菜单等独立控件仍可翻译。
            'comment-card-text', 'pill-comment-anchor-text', 'comment-thread-row',
            'context-provider-hover-card-title', 'context-provider-hover-card-description',
            'automation-name', 'automation-instructions-text', 'automation-instructions-markdown',
            'automation-last-run-error', 'coordinator-worker-card', 'coordinator-card-latest-line',
            'coordinator-welcome', 'transcript-line-text', 'live-user-turn', 'live-agent-turn',
            'voice-transcript-card', 'voice-transcript-summary', 'voice-settings-name', 'voice-picker-name',
            'side-question-question', 'side-question-answer', 'side-question-followup-user',
            'file-title-name', 'custom-view-pane-title',
            'webview-download-open', 'webview-download-filename',
            'webview-prompt-message', 'webview-prompt-origin', 'url-security-host',
            'browser-autocomplete-option', 'browser-url-display',
            'ssh-host-label', 'ssh-config-file-name', 'ssh-connect-host-option',
            'ssh-machine-switcher-wsl-distro', 'cloud-trigger-row', 'sidecar-row', 'running-row',
            'csv-scroll-viewport', 'pdf-text-layer', 'notebook-viewer',
            // 2.39.0 bundle 核验：保护话题标题、摘要、团队智能体名称、凭证主机及报错正文。
            'topic-feed-thread-title', 'topic-feed-thread-summary', 'topic-feed-thread-last-reply',
            'topic-route-match-title', 'sidebar-agent-hover-card-title',
            'sidebar-agent-hover-card-description', 'sidebar-agent-row-summary',
            'coordinator-card-title', 'coordinator-hover-card-title', 'coordinator-settings-name',
            'coordinator-name-input', 'doc-row-title', 'conversation-hover-card-machine-name',
            'teammate-message-bubble', 'feed-card-latest-reply', 'vcs-commit-message',
            'chat-credential-card-hosts', 'automation-command-text', 'automation-error']);
        const fixedSectionIds = new Set(['main-section-header', 'standalone', 'section-standalone',
            'section-coordinator', 'section-team-agents']);
        const controlRoles = new Set(['button', 'menuitem', 'menuitemcheckbox', 'menuitemradio',
            'tab', 'checkbox', 'radio', 'switch', 'combobox', 'searchbox']);
        const read = (element, name) => element.getAttribute(name);
        const has = (element, name) => typeof element.hasAttribute === 'function'
            ? element.hasAttribute(name) : read(element, name) !== null;
        const tagOf = element => String(element.tagName || '').toUpperCase();
        function hard(element, tooltipText = false) {
            if (hardTags.has(tagOf(element))) return true;
            const editable = read(element, 'contenteditable');
            if (editable !== null && ['', 'true', 'plaintext-only'].includes(editable.toLowerCase())) return true;
            if (read(element, 'data-lexical-editor') === 'true' || read(element, 'data-quotable') === 'true'
                || read(element, 'data-quotable-inline') === 'true') return true;
            if (has(element, 'data-project-name') || has(element, 'data-project-label')) return true;
            const role = (read(element, 'role') || '').toLowerCase();
            if (['code', 'img'].includes(role) || (role === 'tooltip' && !tooltipText)) return true;
            const testId = read(element, 'data-testid') || '';
            if (testId === 'section-header' && fixedSectionIds.has(read(element, 'data-section-id') || '')) {
                // 内置固定分组标题（Projects/Conversations/Personal Agents/Team Agents）允许翻译；
                // 用户自定义分组或无 data-section-id 的 section-header 保持保护。
            } else if (hardTestIds.has(testId) || testId.startsWith('conversation-row-')) return true;
            const tokens = (read(element, 'class') || '').split(/[\t\n\f\r ]+/);
            if (tokens.some(token => (classTokens.has(token)
                    && !(tooltipText && role === 'tooltip' && token === 'compact-tooltip'))
                || classFragments.some(fragment => token.includes(fragment)))) return true;
            return tagOf(element) === 'DIV'
                && ['relative', 'w-full', 'select-none', 'cursor-pointer'].every(token => tokens.includes(token));
        }
        function ancestors(node) {
            const elements = [];
            const seen = new Set();
            const active = new Set();
            const pending = [[node, false]];
            while (pending.length) {
                const [current, leaving] = pending.pop();
                if (!current) continue;
                if (leaving) { active.delete(current); continue; }
                if (active.has(current)) return null;
                if (seen.has(current)) continue;
                if (seen.size >= 256) return null;
                seen.add(current);
                active.add(current);
                if (current.nodeType === 1) elements.push(current);
                // Both light-DOM ownership and composed slot/host ancestry must be trusted.
                pending.push([current, true], [current.assignedSlot, false],
                    [current.parentElement || current.parentNode, false], [current.host, false]);
            }
            return elements;
        }
        function chain(node, tooltipText = false) {
            try {
                if (!node || node.isConnected === false) return null;
                const elements = ancestors(node);
                return elements && !elements.some(element => hard(element, tooltipText)) ? elements : null;
            } catch (_) { return null; }
        }
        function hasTokens(element, tag, tokens) {
            if (!element || tagOf(element) !== tag) return false;
            const actual = (read(element, 'class') || '').split(/[\t\n\f\r ]+/);
            return tokens.every(token => actual.includes(token));
        }
        function tooltipScope(tooltip) {
            // CompactTooltipBaseUi (2.32.1) links its portal to the active trigger via aria-describedby.
            // Inspect only metadata; filenames and arbitrary tooltip bodies never establish trust.
            if (!hasTokens(tooltip, 'DIV', ['compact-tooltip'])) return null;
            const id = read(tooltip, 'id');
            const root = tooltip.getRootNode();
            const container = root.nodeType === 9 ? root.body : root;
            if (!id || !container || typeof container.querySelectorAll !== 'function') return null;
            const anchors = Array.from(container.querySelectorAll('[aria-describedby]')).filter(element =>
                read(element, 'data-tooltip-id')
                && (read(element, 'aria-describedby') || '').split(/[\t\n\f\r ]+/).includes(id));
            if (anchors.length !== 1) return null;
            const anchor = anchors[0], elements = chain(anchor);
            const parent = anchor.parentElement;
            if (elements && !elements.some(element => softTags.has(tagOf(element)))) {
                const presets = ['request_review', 'default', 'auto', 'turbo'];
                if (hasTokens(anchor, 'DIV', ['bg-secondary', 'opacity-70', 'flex', 'items-center',
                        'gap-1', 'rounded-full', 'px-1.5', 'text-sm'])
                    && read(parent, 'data-testid') === 'permissions-default-tag'
                    && elements.some(element => read(element, 'data-testid') === 'permissions-menu')
                    && elements.some(element => presets.some(preset =>
                        read(element, 'data-testid') === 'permissions-preset-option-' + preset))) {
                    return 'permissions-default';
                }
                // SIb / Oqc: the queued-message shortcut icon lives in MR/Settings extra-content under agy-card.
                if (/^:r[0-9a-z]+:-[0-9]+(?:-(?:true|false))?$/i.test(read(anchor, 'data-tooltip-id') || '')
                    && hasTokens(anchor, 'SPAN', ['cursor-pointer', 'inline-flex', 'items-center', 'hover:text-foreground'])
                    && hasTokens(parent, 'SPAN', ['flex', 'items-center', 'gap-1', 'text-sm', 'text-muted-foreground'])
                    && parent && parent.parentElement
                    && ((hasTokens(parent.parentElement, 'DIV', ['px-3', 'pb-2', '-mt-1', 'w-full'])
                            && hasTokens(parent.parentElement.parentElement, 'DIV', ['w-full'])
                            && hasTokens(parent.parentElement.parentElement.parentElement, 'DIV', ['agy-card']))
                        || (hasTokens(parent.parentElement, 'DIV', ['w-full'])
                            && elements.some(element => hasTokens(element, 'DIV', ['agy-card']))))) {
                    return 'queued-shortcuts';
                }
            }
            const infoTipIds = new Set([
                'preset-learn-more-tooltip', 'revert-subtitle-info',
                'side-panel-sidebar-documents-info', 'browser-url-bar-info',
                'capture-browser-screenshot-auto-run-tooltip',
                'capture-browser-console-logs-learn-more-tooltip',
                'browser-scroll-learn-more-tooltip-cta',
                'browser-scroll-down-learn-more-tooltip-cta',
                'browser-scroll-up-learn-more-tooltip-cta',
            ]);
            const tipId = read(anchor, 'data-tooltip-id') || '';
            const anchorTag = tagOf(anchor);
            const anchorTestId = read(anchor, 'data-testid') || '';
            const anchorClass = read(anchor, 'class') || '';
            const parentElements = !elements && read(anchor, 'role') === 'img' && parent ? chain(parent) : null;
            const safeChain = elements || parentElements;
            const anchorSafe = !!safeChain
                && !safeChain.some(element => softTags.has(tagOf(element)))
                && !softTags.has(anchorTag)
                && (anchorTag !== 'BUTTON' || anchorTestId === 'customize-sidebar-button');
            if (anchorSafe && (
                infoTipIds.has(tipId)
                || anchorTestId === 'permissions-override-info-icon'
                || anchorTestId === 'model-selector-effort-info'
                || anchorTestId === 'customize-sidebar-button'
                || hasTokens(anchor, 'SPAN', ['inline-flex', 'items-center'])
                || hasTokens(anchor, 'DIV', ['items-center', 'justify-center', 'cursor-help'])
                || (hasTokens(anchor, 'DIV', ['bg-secondary', 'opacity-70', 'flex', 'items-center',
                    'gap-1', 'rounded-full', 'px-1.5', 'text-sm'])
                    && !(read(parent, 'data-testid') || '').endsWith('default-tag')
                    && !(elements && elements.some(el => read(el, 'data-testid') === 'permissions-menu')))
                || (anchorTag === 'SVG' && (tipId.startsWith(':') || anchorClass.includes('h-3')
                    || anchorClass.includes('size-3.5')))
            )) {
                return 'info-tooltip';
            }
            return null;
        }
        function textScope(node) {
            try {
                const elements = chain(node, true);
                if (!elements || elements.some(element => softTags.has(tagOf(element)))) return null;
                const tooltips = elements.filter(element => (read(element, 'role') || '').toLowerCase() === 'tooltip');
                if (!tooltips.length) return 'interface';
                return tooltips.length === 1 ? tooltipScope(tooltips[0]) : null;
            } catch (_) { return null; }
        }
        function allowsText(node) {
            return textScope(node) !== null;
        }
        function acceptsTooltip(scope, raw) {
            // Even an audited default tag can mention a project name: only these fixed bodies translate.
            if (scope === 'permissions-default') {
                return ['Your This Computer setting', 'Your Remote setting'].includes(raw);
            }
            if (scope === 'info-tooltip') {
                return /^Models within this group: .+$/.test(raw)
                    || /^Inherits your Global Permissions when working .+$/.test(raw)
                    || /^(?:Undo restores your entire workspace to its state at this point|This undo action will not make any code changes)[.]$/.test(raw)
                    || /^(?:This project|This workspace) overrides your global permission settings[.]$/.test(raw)
                    || raw === 'Only this conversation uses this preset.'
                    || raw === 'Manually customize individual settings.'
                    || /^A high-risk mode that disables all safety barriers.+/.test(raw)
                    || raw === 'The agent auto-executes commands matched by an allow list entry.'
                    || raw === 'Terminal commands always require review and the agent cannot access files outside of its given workspaces.'
                    || raw === 'Controls how much time and quota the model spends reasoning before responding. Higher effort improves accuracy on hard problems, at the cost of slower responses and higher quota use.'
                    || raw === 'Artifacts like Google Docs, PDFs, Office documents (Word, Excel, PowerPoint), etc. Everything else the agent creates is under Artifacts.'
                    || raw === 'Some sites block embedding (via X-Frame-Options or CSP) and will show a fallback message. Blocked-page detection is best-effort (based on a load timeout), so it may occasionally be wrong. Use "Open in new tab" if a page doesn\'t load.'
                    || raw === 'Agent can scroll on browser pages to access more content.'
                    || raw === 'Agent can retrieve console logs from the browser and return it for further processing.'
                    || raw === "When Turbo mode is on, the agent will automatically capture screenshots in the Browser without explicit user input. You can toggle this setting in Antigravity's settings."
                    || raw === 'Click to learn more about sources'
                    || raw === 'Work in Google3. Create conversations in new and existing workspaces.'
                    || raw === 'Cannot parse folder URI.'
                    || raw === 'Customize Sidebar'
                    || raw === 'For speed and efficiency in execution tasks';
            }
            return scope === 'queued-shortcuts'
                && /^(?:Enter|Alt[+]Enter|Ctrl[+]Enter|\u23ce|\u2325\u23ce|\u2318\u23ce) (?:Sends immediately|Queues after the turn|On empty prompt, sends next in queue)$/.test(raw);
        }
        function allowsAttribute(element, name) {
            if (!attributes.includes(name) || !element || element.nodeType !== 1) return false;
            const elements = chain(element);
            if (!elements) return false;
            const tag = tagOf(element);
            if (softTags.has(tag)) {
                return ['INPUT', 'TEXTAREA'].includes(tag) && ['placeholder', 'aria-placeholder'].includes(name)
                    && !elements.slice(1).some(parent => softTags.has(tagOf(parent)));
            }
            if (elements.some(parent => softTags.has(tagOf(parent)))) return false;
            if (['placeholder', 'aria-placeholder'].includes(name)) return false;
            if (tag === 'IMG' || tag === 'VIDEO' || tag === 'AUDIO') return false;
            const role = (read(element, 'role') || '').toLowerCase();
            return tag === 'BUTTON' || controlRoles.has(role)
                || Object.prototype.hasOwnProperty.call(staticLabels, read(element, 'data-testid') || '');
        }
        function staticOwner(node) {
            const elements = chain(node);
            if (!elements || node.isConnected === false) return null;
            for (const element of elements) {
                if (has(element, 'hidden') || has(element, 'inert')
                    || (read(element, 'aria-hidden') || '').toLowerCase() === 'true') return null;
            }
            // Only audited marker/value pairs may leave the page as text.
            for (const element of elements) {
                const testId = read(element, 'data-testid') || '';
                if (Object.prototype.hasOwnProperty.call(staticLabels, testId)) return testId;
            }
            return null;
        }
        function collectionSource(node, attribute = null) {
            try {
                if (attribute === null) {
                    return node.nodeType === 3 && allowsText(node) && staticOwner(node) ? 'text' : null;
                }
                return allowsAttribute(node, attribute) && staticOwner(node) ? attribute : null;
            } catch (_) { return null; }
        }
        function usableText(raw) {
            if (typeof raw !== 'string') return false;
            const text = raw.trim();
            return text.length >= 2 && text.length <= 120 && /[A-Za-z]{2}/.test(text)
                && !/[\u3400-\u9fff]/.test(text)
                && !/[@{};]|https?:\/\/|[A-Za-z]:[\\/]|(?:^|[ ])(?:~?\/|\\\\)/i.test(text);
        }
        function acceptsStatic(node, attribute, raw) {
            if (!collectionSource(node, attribute) || !usableText(raw)) return false;
            const owner = staticOwner(node);
            return staticLabels[owner].includes(raw.replace(/\s+/g, ' ').trim());
        }
        return {sources, attributes, boundaryAttributes, allowsText, textScope, acceptsTooltip, allowsAttribute,
            collectionSource, acceptsStatic, usableText};
    })()""".replace("SOURCES", json.dumps(SOURCES)).replace("STATIC_LABELS", json.dumps(STATIC_LABELS))
