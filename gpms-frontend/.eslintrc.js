module.exports = {
  root: true,
  env: {
    browser: true,
    es2022: true,
    node: true,
  },
  parserOptions: {
    ecmaVersion: "latest",
    sourceType: "module",
  },
  extends: [
    "plugin:vue/vue3-essential",
    "eslint:recommended",
  ],
  ignorePatterns: [
    "dist/",
    "node_modules/",
    "src/shared-project-v4/",
    "*.d.ts",
  ],
  rules: {
    "no-unused-vars": [
      "warn",
      {
        varsIgnorePattern: "^_",
        argsIgnorePattern: "^_",
        caughtErrorsIgnorePattern: "^_",
      },
    ],
    "vue/multi-word-component-names": "off",
  },
};
