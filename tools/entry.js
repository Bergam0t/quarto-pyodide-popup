// The parts of CodeMirror that pyodide-popup.js uses. Built into one file in the
// extension by build.mjs, so that a new release can't change or break a deck.
import { basicSetup } from "codemirror";
import { EditorState, Prec } from "@codemirror/state";
import { EditorView, keymap } from "@codemirror/view";
import { indentUnit } from "@codemirror/language";
import { indentWithTab } from "@codemirror/commands";
import { python } from "@codemirror/lang-python";
import { oneDark } from "@codemirror/theme-one-dark";

window.PyodidePopupCodeMirror = {
  basicSetup,
  EditorState,
  Prec,
  EditorView,
  keymap,
  indentUnit,
  indentWithTab,
  python,
  oneDark
};
