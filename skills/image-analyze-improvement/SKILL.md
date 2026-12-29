---
name: image-analyze-improvement
description: "Invoke when the user uploads an image for analysis; image analysis auxiliary enhancement. Analyze the structure, layout, content, and style of the image, and understand the business interaction logic based on the content; output the analysis result in structured markdown and create a new md file to save the result. Trigger scenarios: (1) the user uploads an image and requests analysis of the UI interface, page layout, or component structure; (2) the user needs to convert image content into a structured document; (3) the user needs a detailed description and documentation of a design mockup."
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Image Analysis Enhancement Skill

Perform in-depth structured analysis on images uploaded by the user and output detailed markdown documents.

## Workflow

### 1. Receive the image analysis request

When the user uploads an image and requests analysis, you must first fully read the current skill requirements, then use the `AnalyzeImage` tool to analyze the structure, layout, content, and style of the image, and understand the business interaction logic based on the content.

### 2. Perform structured analysis

Describe the interface/component deterministically along the four dimensions of Position, Content, Interaction, and Style, ensuring the output can be directly turned into UI code.

| Dimension | Meaning | Core Question |
|------|----------|----------|
| Position | Defines the layout structure, hierarchy, and relative position | Where is the component displayed? |
| Content | Specifies the component type, text, and data content | What information is displayed? |
| Interaction | Defines the interaction behavior and state-change logic | How does the content change dynamically? |
| Style | Constrains visual presentation, dimensions, and color specifications | What visual effect is presented? |

---

#### I. Description order principles
1. From whole to part: first define the page's top-level regions (top navigation, main content area, bottom bar, etc.), then break down internal components layer by layer.
2. Top to bottom: within the same level, describe in visual vertical order.
3. Left to right: for sibling components arranged horizontally, describe in left-to-right order.

#### II. Hierarchy relationship expression
- Parent-child relationships: use "contains, located inside..., belongs to, nested in" to describe the hierarchy.
  Example: the search box is located inside the top navigation bar.
- Sibling relationships: use "parallel, adjacent, left/right, above/below" to describe peer positions.
  Example: the two buttons are arranged horizontally in parallel, with the Cancel button to the left of the Confirm button.

#### III. Quantification and precision description requirements
1. Alignment and spacing
   Specify the alignment method (left-aligned, centered, right-aligned) and use concrete values (e.g., spacing 16px).
2. Component naming conventions
   Use industry-standard names and standard component names (e.g., input box, button, card), preferring DevUI components.
3. Full coverage of boundary states
   You must describe key states such as default, disabled, loading, error, and empty data.
4. No vague expressions
   Do not use "large, small, light red, nearby"; uniformly use numeric/hex color values.
5. Image placeholder rules
   - When image slicing is needed: first use an image placeholder of equal size, e.g., use https://dummyimage.com/24x24 for a 24px image.
   - Low-fidelity/hand-drawn drafts: focus on analyzing layout, components, and interaction.
6. Text completeness
   All visible text in the image must be fully extracted and described.

---

#### IV. Detailed description specifications
##### 1. Layout description
- First describe the overall region division, then break down local details.
- Clearly express parent-child nesting and sibling arrangement relationships.

##### 2. Position description
- Use precise directions: above, below, left, right, center, top-left corner, bottom-right corner.
- Specify the relative position between modules, and between modules and the parent container.
- Quantify same-level spacing; do not use "beside, nearby, around".

##### 3. Size description
- Use fixed values: width 120px, height 40px, spacing 16px.
- Use ratios/placeholders: fill the full width, occupy the remaining space, width occupies 80% of the page.
- Do not use "large, small, wide, narrow".

##### 4. Color description
- Prefer hexadecimal: background color #ffffff, border color #e0e0e0.
- Semantic naming may be used: theme blue, warning orange, success green.
- Do not use "light color, dark color, bright color".

##### 5. State description
- Cover: default, hover, active, disabled, error, loading, empty data, and other states.
- Specify state changes: e.g., the background color changes to #f5f5f5 on hover.

##### 6. Arrangement description
- Vertical arrangement: components are laid out top to bottom.
- Horizontal arrangement: components are laid out left to right.
- Distribution method: evenly distributed, center-aligned, left-aligned, right-aligned.
- Fixed positioning: fixed at the top/bottom of the page.

---

##### Core goal
Clear structure + quantified values + complete states, fully covering the five major dimensions of layout, components, content, style, and interaction; all descriptions are unique and executable.

### 3. Output the analysis result

Output the analysis result in markdown format according to the standard template

### 4. Save the analysis result

Save the analysis result as a new markdown file, with the file naming format: `image-analysis-{pageName}.md`

## Output requirements

1. Use standard markdown format
2. Clear hierarchy, using headings for levels
3. **Provide two output forms at the same time**:
   - **Markdown text description**: a detailed description of the layout structure, component content, and interaction logic
   - **JSON structured data**: use a standardized layout structure to describe the page layout
4. Use bold or lists for key information
5. Use hexadecimal format for color values
6. Use concrete values for dimensions
7. Complete interaction logic description
8. The JSON structure must contain the following core fields:
   - `order`: arrangement direction (vertical or horizontal)
   - `children`: array of child components
   - `spacing`: spacing configuration (between, marginTop, left, right, etc.)
   - `align`: alignment method (left, center, right)
   - `fixed`: whether fixed positioning
   - `distribution`: distribution method (equal means evenly distributed)

## References

## Image analysis output template

This document provides the standard output format template and example for image analysis.

## Standard template structure

````markdown
## Overall page structure analysis

*   **Page type**: [page type description]
*   **Layout structure**: [layout structure description]
*   **Visual style**: [visual style description]

---

## Layout structure

**Overall structure**: [describe the main region division of the page, top to bottom, left to right, whole to part]

**[Region name]**: located at [position description], contains [component list], [arrangement description].

[Describe the internal structure of each region layer by layer, reflecting parent-child and sibling relationships]

---

## JSON structured data

```json
{
  "layout": {
    "order": "vertical",
    "sections": [
      {
        "name": "[Region name]",
        "order": "[Arrangement direction]",
        "children": [
          {
            "name": "[Component name]",
            "alignment": "[Alignment method]",
            "spacing": { "left": 16, "right": 16 }
          }
        ],
        "spacing": { "between": 16 },
        "align": "[Alignment method]"
      }
    ]
  }
}
```

**JSON field descriptions**:
- `order`: arrangement direction (vertical or horizontal)
- `children`: array of child components, describing the nested structure
- `spacing.between`: spacing between sibling elements
- `spacing.marginTop`: spacing from the element above
- `fixed`: whether fixed positioning (true/false)
- `distribution`: distribution method (equal means evenly distributed)
- `align`: alignment method (left/center/right)
- `repeated`: whether it is a repeated item (e.g., a list item)
- `type`: component type (e.g., Button, Select, Table, etc.)
- `props`: component property configuration
- `states`: list of component states (e.g., the different states of a status indicator)
- `interactions`: interaction behavior definitions (e.g., click, change, etc.)
- `purpose`: component function description
- `require`: whether it is a required field
- `placeholder`: placeholder text
- `icon`: icon
- `menuItems`: represents dropdown menu items
- `tooltip`: tooltip text

### Available DevUI components

| Category | Component name | Chinese name | Purpose description |
|------|----------|----------|----------|
| **Basic components** | Button | Button | Trigger actions, submit forms, navigate |
| | Input | Input | Single-line text input, username/password, etc. |
| | Search | Search box | Keyword search, real-time filtering |
| | Checkbox | Checkbox | Multi-select scenarios, batch selection |
| | Radio | Radio button | Single-select scenarios, state switching |
| | Select | Select | Single select when there are many options |
| | Switch | Switch | Two-state toggle |
| | Slider | Slider | Numeric range selection |
| | Rate | Rating | Rating, star rating |
| | ColorPicker | Color picker | Color value selection |
| | Upload | Upload | File/image upload |
| **Form components** | Form | Form | Data collection, information entry, including form-lable |
| | DatePicker | Date picker | Date selection |
| | TimePicker | Time picker | Time selection |
| | RangeTimePicker | Time range picker | Date/time range selection |
| | InputNumber | Number input | Numeric input, step adjustment |
| | Textarea | Textarea | Long text, description information |
| | Cascader | Cascader | Multi-level cascading selection |
| | TreeSelect | Tree select | Tree structure single/multi-select |
| | Transfer | Transfer | Dual-column multi-select, data transfer |
| **Navigation components** | Menu | Menu | Navigation menu, feature entry |
| | Tabs | Tabs | Categorized content display |
| | Breadcrumb | Breadcrumb | Path navigation, hierarchy display |
| | Steps | Steps | Process guidance, progress display |
| | Anchor | Anchor | In-page quick positioning |
| **Data display** | DataGrid | Data grid | Data list, batch operations |
| | Tree | Tree | Hierarchical data display |
| | Card | Card | Aggregated information display |
| | List | List | Listing of similar data |
| | Tag | Tag | Categorization marks, status identification |
| | Badge | Badge | Count hint, status badge |
| | Avatar | Avatar | User avatar display |
| | Tooltip | Tooltip | Hover information hint |
| | Progress | Progress bar | Task progress display |
| | Statistic | Statistic | Key metric display |
| **Feedback components** | Modal | Modal | Important operation confirmation, form editing |
| | Drawer | Drawer | Side panel detail display, form editing |
| | Notification | Notification | System messages, operation feedback |
| | Alert | Alert | Important information hint |
| | Loading | Loading | Async operation waiting |
| **Layout components** | Layout | Layout | Overall page layout |
| | Splitter | Splitter | Region splitting, resizable |
| | Collapse | Collapse | Content collapse and expand |
| **Chart components** | LineChart | Line chart | Trend change display |
| | BarChart | Bar chart | Data comparison display |
| | PieChart | Pie chart | Proportion distribution display |
| | RadarChart | Radar chart | Multi-dimensional comparison |
| | GaugeChart | Gauge chart | Metric progress display |
| | FunnelChart | Funnel chart | Conversion rate analysis |
| **Other components** | RuledPagination | Ruled pagination | Complex pagination scenarios |
| | NoData | No data | No-data state display |
| | CategorySearch | Category search | Multi-condition combined search |
| | BatchOperation | Batch operation | Batch data processing |


## Interaction logic

### 1. [Interaction scenario name]
*   [Interaction behavior description]
````

## Complete example: Resource pool management list page

## Overall page structure analysis

*   **Page type**: Web backend management system / resource management list page
*   **Layout structure**: the page is divided top to bottom into three main regions: top title row, main content area, bottom pagination area
*   **Visual style**: DevUI design specification, modern flat design, light theme (gray-white background), emphasizing data readability. Uses status icons of different colors (green, blue, orange) to distinguish the running state of resource pools

---

## Layout structure

**Overall structure**: the page is divided top to bottom into three main regions: top title row, main content area, bottom pagination area.

**Top title row**: located at the very top of the page, contains the page title "Resource Pool Management", larger font size, dark gray, left-aligned.

**Main content area**: located below the top title row, occupying the main body of the page, internally arranged top to bottom as follows:

1. Top operation bar: located at the top of the main content area, internally arranged horizontally left to right with three components, spacing 16 pixels:
   · New button: black background button, with a plus icon, text "New Resource Pool", used to add data.
   · Type filter dropdown: text "All Types", with a down arrow, width 104px, used to filter by type.
   · Search box: white background input box, with a magnifier icon and placeholder text "Please enter keywords to search", width 300px, supports fuzzy query.

2. Data table area: located below the top operation bar, occupying the remaining space, contains two parts, table header and table body:
   · Table header: white background, dark gray text, arranged left to right as: checkbox (for select all), resource pool name, status, Runner count, online Runner count, network configuration, description, create time, operation. The status column supports filtering, and create time supports sorting.
   · Table body: contains multiple rows of data records, each row represents a resource pool, row height 48px, with a subtle divider between rows. Each row contains:
     - Checkbox: for single-row selection
     - Resource pool name: text form, e.g., "Custom Runner Resource Pool"
     - Status: a combination of a colored dot icon + text (green dot + "Online", orange triangle + "Offline", blue dot + "Running")
     - Runner count: numeric text
     - Online Runner count: numeric text
     - Network configuration: text form
     - Description: long text, supports ellipsis display
     - Create time: date-time format, e.g., "2021-03-15 14:23"
     - Operation: fixed column on the right, contains three icon buttons (edit pencil, view eye, more three-dot), spacing 8px

**Bottom pagination area**: located at the very bottom of the page, right-aligned, spacing 16px from the table area, contains a pagination component (previous page, page number, next page, items per page selector).

---

## JSON structured data

```json
{
  "layout": {
    "order": "vertical",
    "sections": [
      {
        "name": "Top title row",
        "order": "horizontal",
        "children": [
          { "name": "Page title", "text": "Resource Pool Management", "fontSize": 20, "color": "#5e6d82", "align": "left" }
        ]
      },
      {
        "name": "Main content area",
        "order": "vertical",
        "children": [
          {
            "name": "Top operation bar",
            "order": "horizontal",
            "spacing": { "between": 16 },
            "children": [
              {
                "name": "New button",
                "type": "Button",
                "text": "New Resource Pool",
                "icon": "plus",
                "variant": "primary",
                "backgroundColor": "#000000",
                "interactions": { "click": "Open the form modal or drawer for creating a new resource pool" },
                "purpose": "Add resource pool data"
              },
              {
                "name": "Type filter",
                "type": "Select",
                "placeholder": "All Types",
                "width": 104,
                "showArrow": true,
                "interactions": { "change": "Filter resource pools of a specific type, update the table data" },
                "purpose": "Filter resource pools by type"
              },
              {
                "name": "Search box",
                "type": "Search",
                "placeholder": "Please enter keywords to search",
                "width": 300,
                "icon": "search",
                "iconPosition": "left",
                "interactions": {
                  "search": "Fuzzy-search resource pool name, description, and other fields by keyword",
                  "clear": "Clear search conditions, restore default data"
                },
                "purpose": "Keyword search for resource pools"
              }
            ]
          },
          {
            "name": "Data table area",
            "type": "Table",
            "order": "vertical",
            "spacing": { "marginTop": 16 },
            "interactions": {
              "rowClick": "View details or select a row",
              "headerClick": "Sort or filter",
              "cellHover": "Show full content (for ellipsis text)",
              "checkboxChange": "Select or deselect a row"
            },
            "purpose": "Display resource pool list data, support sorting, filtering, selection, and operations",
            "children": [
              {
                "name": "Table header",
                "type": "TableHeader",
                "order": "horizontal",
                "backgroundColor": "#ffffff",
                "color": "#5e6d82",
                "children": [
                  { "name": "Checkbox", "type": "Checkbox", "purpose": "Select all" },
                  { "name": "Resource pool name", "field": "name", "width": 180, "align": "left" },
                  { "name": "Status", "field": "status", "width": 100, "align": "left", "filterable": true },
                  { "name": "Runner count", "field": "runnerCount", "width": 120, "align": "left", "sortable": true },
                  { "name": "Online Runner count", "field": "onlineRunnerCount", "width": 140, "align": "left", "sortable": true },
                  { "name": "Network configuration", "field": "networkConfig", "width": 120, "align": "left" },
                  { "name": "Description", "field": "description", "width": 200, "align": "left", "ellipsis": true },
                  { "name": "Create time", "field": "createTime", "width": 160, "align": "left", "sortable": true },
                  { "name": "Operation", "field": "operation", "width": 120, "align": "left", "fixed": "right" }
                ]
              },
              {
                "name": "Table body",
                "type": "TableBody",
                "order": "vertical",
                "rowHeight": 48,
                "children": [
                  {
                    "name": "Data row",
                    "repeated": true,
                    "order": "horizontal",
                    "children": [
                      { "name": "Checkbox", "type": "Checkbox" },
                      { "name": "Resource pool name", "type": "Text" },
                      {
                        "name": "Status",
                        "type": "StatusIndicator",
                        "states": [
                          { "value": "online", "label": "Online", "icon": "circle", "color": "#52c41a" },
                          { "value": "offline", "label": "Offline", "icon": "triangle", "color": "#fa8c16" },
                          { "value": "running", "label": "Running", "icon": "circle", "color": "#1890ff" }
                        ],
                        "purpose": "Quickly identify the health status of the resource pool"
                      },
                      { "name": "Runner count", "type": "Number" },
                      { "name": "Online Runner count", "type": "Number" },
                      { "name": "Network configuration", "type": "Text" },
                      { "name": "Description", "type": "Text", "ellipsis": true },
                      { "name": "Create time", "type": "DateTime", "format": "YYYY-MM-DD HH:mm" },
                      {
                        "name": "Operation",
                        "type": "ButtonGroup",
                        "order": "horizontal",
                        "spacing": { "between": 8 },
                        "interactions": { "hover": "Icon changes color or shows a tooltip" },
                        "children": [
                          { "name": "Edit", "type": "Icon", "icon": "edit", "tooltip": "Edit", "purpose": "Modify resource pool configuration" },
                          { "name": "View", "type": "Icon", "icon": "eye", "tooltip": "View", "purpose": "View details" },
                          { "name": "More", "type": "DropdownIcon", "icon": "more", "tooltip": "More", "menuItems": ["Delete", "Copy", "Reset"] }
                        ]
                      }
                    ]
                  }
                ]
              }
            ]
          }
        ]
      },
      {
        "name": "Bottom pagination area",
        "order": "horizontal",
        "spacing": { "marginTop": 16 },
        "align": "right",
        "children": [
          {
            "name": "Pagination component",
            "type": "Pagination",
            "features": {
              "showSizeChanger": true,
              "showQuickJumper": true,
              "showTotal": true
            },
            "purpose": "Data pagination navigation"
          }
        ]
      }
    ]
  }
}
```

**Notes**: In JSON, order represents the arrangement direction (vertical or horizontal), spacing.between is the spacing between sibling elements, spacing.marginTop is the spacing from the element above, fixed indicates fixed positioning, repeated indicates whether it is a repeated item (e.g., a table row), filterable indicates whether it is filterable, sortable indicates whether it is sortable, ellipsis indicates whether ellipsis display is supported, type represents the component type, props represents component properties, states represents the list of states, require indicates a required field, placeholder represents placeholder text, icon represents an icon, iconPosition represents the icon position, menuItems represents dropdown menu items, tooltip represents tooltip text, interactions represents interaction behaviors, purpose represents the function description. More fields (such as padding, margin, zIndex, etc.) can be extended according to the actual design system.

---

## Interaction logic

### 1. Data loading and display
*   On page load, the first page of data is displayed by default (135 records in total, 10 per page).
*   The table is displayed sorted by "Create time" in descending order.
*   A Loading state is shown during data loading.

### 2. Filtering and search
*   **Keyword search**: the user enters a keyword in the search box (e.g., "South China"), and the search is triggered in real time or after pressing Enter; the table automatically filters rows matching the resource pool name, description, and other fields.
*   **Type filter**: click the "All Types" dropdown menu and select a specific type (e.g., "Custom"); the table shows only resource pools of that type.
*   **Status filter**: click the filter icon in the "Status" column header and select a specific status (e.g., "Online"); the table shows only resource pools with that status.
*   **Combined filtering**: supports combined filtering conditions of keyword, type, and status.

### 3. Sorting
*   Click the "Create time", "Runner count", "Online Runner count", and other column headers to toggle ascending/descending order.
*   The sort icon shows the current sort state (up arrow/down arrow).

### 4. Batch operations
* Follow component best practices

### 5. Single-row operations
*   **Edit**: click the pencil icon to open the edit modal or drawer, pre-filled with the current row data, supporting save after modification.
*   **View**: click the eye icon to jump to the detail page or open a detail preview modal.
*   **More operations**: click the three-dot icon to expand the dropdown menu, containing operations such as "Delete", "Copy", "Reset".

### 6. Pagination interaction
* Follow component best practices

### 7. Status monitoring
*   Users can quickly determine which resource pools are abnormal (orange "Offline") or running (blue "Running") through the color and text of the "Status" column.
*   The comparison between "Runner count" and "Online Runner count" can reflect resource utilization.
