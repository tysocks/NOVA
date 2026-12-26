# Example: create form inside a floating window

Matches Configurations › Create and the other library forms. Open it from a manager’s `+`, not from a new page.

```javascript
openAppWindow(
  "Example",
  `<div class="formStack">
     <div class="formField">
       <label for="ex_name">Name<span class="reqMark">*</span></label>
       <input id="ex_name" class="formNameInput" type="text" spellcheck="false" />
     </div>
     <p class="formFieldHint" id="ex_name_hint" hidden></p>
   </div>
   <div class="modalActions modalActionsIconOnly">
     <button type="button" id="modalSaveCloseBtn" class="iconActionBtn" aria-label="Save">
       <!-- existing floppy SVG used by other forms -->
     </button>
   </div>`,
  async () => {
    const name = document.getElementById("ex_name").value.trim();
    if (!name) {
      const hint = document.getElementById("ex_name_hint");
      hint.hidden = false;
      hint.textContent = "Name is required.";
      return false; // keep the window open
    }
    return true;
  },
  { floating: true, size: "modalAliasForm", closable: true,
    titleHtml: exampleWindowTitleHtml("Manager", "Create") }
);
```

The title helper should follow the existing icon + chevron pattern (`limitsWindowTitleHtml` and its siblings), not a new breadcrumb component.

Bordered fields stay in `.formField`. Choices that live in an existing property table stay borderless `.novaSelect` rows. Do not mix those treatments in one new column.

Destructive delete of a saved row uses `confirm` with the row’s name. Feedback after save is `setStatus`, not an alert inside the plot.
