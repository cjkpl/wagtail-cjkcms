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

The default `cjkcms/snippets/frontend_assets.html` groups stylesheets into five
Django template blocks. Each follows the site's Layout settings unless overridden.

| Block | Stylesheet |
| --- | --- |
| `theme_css` | Theme CSS or the Webpack stylesheet pack |
| `custom_colors` | Project CSS variables for the custom color scheme |
| `bootstrap_icons` | Local Bootstrap Icons |
| `font_awesome` | Font Awesome from the CDN |
| `custom_font` | Custom font stylesheet and body font rule |

To omit Bootstrap Icons on a page, create `myapp/compact_assets.html` in
your project's templates directory.

```django
{% extends "cjkcms/snippets/frontend_assets.html" %}
{% block bootstrap_icons %}{% endblock %}
```

Include that file in the page template's `frontend_assets` block.

```django
{% extends "cjkcms/pages/web_page.html" %}
{% block frontend_assets %}
    {% include "myapp/compact_assets.html" %}
{% endblock %}
```

Django renders included templates separately, so define the stylesheet blocks
in the template extending the asset snippet. The page's `frontend_scripts`
block still controls the theme JavaScript.
