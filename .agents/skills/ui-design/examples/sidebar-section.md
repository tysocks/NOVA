# Example: sidebar section that matches the shell

Feature placement (the rail id, the feature id, the data) belongs in the feature tree. This example is only the visual shape. It is not a new component.

```html
<section class="toolbarSection" data-section="example" id="section_example">
  <div class="toolbarSectionHeader">
    <h3>Example</h3>
    <div class="headerBtns">
      <button id="addExampleBtn" class="addBtn" type="button" title="Add example" aria-label="Add example">
        <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><!-- 12px path, currentColor --></svg>
      </button>
    </div>
  </div>
  <div id="exampleList" class="list"></div>
</section>
```

Rows that `renderList` creates should be `.item` with `.itemPrimary` (27px, ellipsis, `.active` for selection). Empty text is a short dim sentence passed into `renderList`, so it sits at the top of the list.

Do not:

- Add a filled button in the header.
- Set the `h3` larger than `0.78rem`.
- Open a new route. A create action calls `openAppWindow` with `floating: true` and an existing size (`modalAliasForm` or `default`).
- Report success or failure anywhere except `setStatus`.
