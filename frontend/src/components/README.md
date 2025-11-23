# Components

## CodeEditor

The `CodeEditor` component provides a professional code editing experience using Monaco Editor (the same editor that powers VS Code).

### Features

✅ **Monaco Editor Integration** - Full-featured code editor with syntax highlighting
✅ **Language Selector** - Dropdown to select from 6 supported languages (Java, Python, JavaScript, C#, SQL, YAML)
✅ **Syntax Highlighting** - Automatic syntax highlighting based on selected language
✅ **Character Count** - Real-time display of character count
✅ **Large Code Warning** - Warning message for code snippets over 10,000 characters

### Requirements Satisfied

- **2.1**: Monaco editor component displayed on frontend load
- **2.2**: Syntax highlighting applied based on selected language
- **2.3**: Syntax highlighting updates when language selection changes
- **2.4**: Warning displayed for code over 10,000 characters

### Usage

```tsx
import { CodeEditor } from './components';
import { useState } from 'react';
import { SupportedLanguage } from './types';

function App() {
  const [code, setCode] = useState('');
  const [language, setLanguage] = useState<SupportedLanguage>('javascript');

  return (
    <CodeEditor
      value={code}
      language={language}
      onChange={setCode}
      onLanguageChange={setLanguage}
    />
  );
}
```

### Props

| Prop | Type | Description |
|------|------|-------------|
| `value` | `string` | Current code content |
| `language` | `SupportedLanguage` | Selected programming language |
| `onChange` | `(value: string) => void` | Callback when code changes |
| `onLanguageChange` | `(lang: SupportedLanguage) => void` | Callback when language changes |

### Implementation Details

- **Language Mapping**: Maps our `SupportedLanguage` types to Monaco's language identifiers
- **Editor Options**: Configured with sensible defaults (no minimap, word wrap, line numbers)
- **Styling**: Uses TailwindCSS for consistent styling with the rest of the application
- **Accessibility**: Includes proper labels and semantic HTML

### Dependencies

- `@monaco-editor/react` - React wrapper for Monaco Editor
- `react` - React library
- TailwindCSS - For styling
