import react from 'eslint-plugin-react'
import js from '@eslint/js'
import globals from 'globals'

export default [
  { ignores: ['dist/**'] },
  {
    files: ['src/**/*.{js,jsx}', 'public/sw.js', 'vite.config.js'],
    languageOptions: {
      globals: { ...globals.browser, ...globals.node, ...globals.serviceworker },
      parserOptions: { ecmaFeatures: { jsx: true } },
    },
    plugins: { react },
    rules: { ...js.configs.recommended.rules, 'react/jsx-uses-vars': 'error' },
  },
]
