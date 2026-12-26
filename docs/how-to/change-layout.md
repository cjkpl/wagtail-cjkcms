# Changing page layout

CjkCMS has 25+ bootstrap-based themes built in. You can change the layout of your page by selecting a theme from the `Layout` dropdown in the `Settings` tab of the admin interface.

There are three elements that can be changed:

1. Navbar: leave default to auto-adjust to the theme, or force a light or dark navbar.

2. Navbar CSS - add custom CSS class to the navbar, e.g. "bg-dark text-white", or "text-primary" etc.

3. The main theme for the website. Under `Theming`, choose one of the available Bootstrap 5 themes. Alternatively, choose `Python Webpack Boilerplate` to use a custom-built theme. 

To use the `Webpack boilerplate`, quick-start a your project using `template=webpack` option, or see [here](https://github.com/AccordBox/python-webpack-boilerplate) for instructions of manual integration of the webpack boilerplate.

CjkCMS offers: 
- standard Bootstrap 5 theme, from a CDN or, with `Bootstrap 5 (local)`, from your own
  static files, for sites which must not load files from third parties
- all [Bootswatch](https://bootswatch.com/) themes
- light and dark [MDBootstrap](https://mdbootstrap.com/) themes

## Choose stylesheets for one page template

Since CjkCMS 26.12.3, you can skip Bootstrap Icons and Font Awesome on a
landing page while keeping both enabled elsewhere. The theme and other
stylesheets still follow **Settings → Layout**.

### 1. Create the asset template

<!-- Keep Django examples literal in GitHub Pages. {% raw %} -->

Save this as `templates/myapp/landing_assets.html` in your Django app.
An empty block omits that stylesheet. To keep Font Awesome, remove the
`font_awesome` line.

```django
{% extends "cjkcms/snippets/frontend_assets.html" %}

{% block bootstrap_icons %}{% endblock %}
{% block font_awesome %}{% endblock %}
```

### 2. Include it in the landing page

Save this as `templates/myapp/landing.html`. If you already have a landing
page template, add just the `frontend_assets` block to it.

```django
{% extends "cjkcms/pages/web_page.html" %}

{% block frontend_assets %}
    {% include "myapp/landing_assets.html" %}
{% endblock %}
```

Django renders included templates separately. Put the individual stylesheet
overrides in `landing_assets.html`. Defining them directly in `landing.html`
has no effect.

<!-- {% endraw %} -->

### 3. Select the template in Wagtail

If the page already uses your template, skip this step. Otherwise, add the
new choice in your Django settings. This example keeps the default choices
and adds one for the `WebPage` model.

```python
from cjkcms.settings import _DefaultSettings

CJKCMS_FRONTEND_TEMPLATES_PAGES = {
    **_DefaultSettings.CJKCMS_FRONTEND_TEMPLATES_PAGES,
    "webpage": [("myapp/landing.html", "Landing page")],
}
```

If you already define this setting, append the tuple to your existing
`"webpage"` list. For a different page model, use its lowercase class name.

Restart Django, edit the page and choose **Layout → Visual Design → Template
→ Landing page**. Preview the page and check its HTML source. The theme
stylesheet should still appear, with no links to `bootstrap-icons.css` or
`font-awesome/`. Check the navbar and footer for missing icons before publishing.

### Available stylesheet blocks

| Block | Stylesheet |
| --- | --- |
| `theme_css` | Theme CSS or the Webpack stylesheet pack |
| `custom_colors` | Project CSS variables for the custom color scheme |
| `bootstrap_icons` | Local Bootstrap Icons |
| `font_awesome` | Font Awesome from the CDN |
| `custom_font` | Custom font stylesheet and body font rule |

The page's `frontend_scripts` block controls theme JavaScript separately.
