# Add sharing and edit controls

Use the following template includes only where you want these controls. Run
`collectstatic` when deploying the sharing components. Their styles and script
are local. Bootstrap Icons are optional, since each control has a text label.

<!-- Keep Django examples literal in GitHub Pages. {% raw %} -->

## Inline sharing buttons

```django
{% include "cjkcms/snippets/social_share/share-buttons.html" %}
```

The buttons open Facebook, X, Telegram and WhatsApp in new tabs. They work
without JavaScript. No social network SDK is loaded. Override
`cjkcms/snippets/social_share/share-links.html` to change the links in both
the inline and dialog versions.

By default the component shares the current Wagtail page's public URL. Without
a page it uses the request path and leaves out the query string. To share
another public page or a specific URL, pass `share_link`. Relative URLs require
a request. An explicit URL keeps its query and fragment, so avoid private links
and tokens. `button_opacity` controls the background opacity from 0 to 1.

```django
{% include "cjkcms/snippets/social_share/share-buttons.html" with share_link=article button_opacity="0.9" %}
```

## Share dialog

Use a button anywhere on the page and include the dialog once outside any form.

```django
<button type="button" data-share-button>Share</button>
{% include "cjkcms/snippets/social_share/share-popup.html" with share_modal_title="Share this page" %}
```

For several dialogs, match each trigger to a unique `share_id`.

```django
<button type="button" data-share-button="report">Share report</button>
{% include "cjkcms/snippets/social_share/share-popup.html" with share_id="report" share_link=report_url %}
```

The dialog supports Escape and a close button. If clipboard access fails, it
selects the URL for manual copying.

## Page and snippet editing

```django
{% include "cjkcms/snippets/edit-page-button.html" with instance=page type="main_button" text="Edit this page" %}
{% include "cjkcms/snippets/edit-page-button.html" with instance=navbar type="link" text="Edit navigation" %}
```

<!-- {% endraw %} -->

Pass a saved page or registered snippet. The request user must have Wagtail
admin access and permission to edit that object. Keep these links outside
shared cache fragments or vary the cache by user.

Use `type="link"` (default), `type="button"` or `type="main_button"` for a fixed
button. `title`, `text` and `styling` set the tooltip, label and extra CSS classes.
An optional local `link` overrides the Wagtail destination after permission
checks. An external destination falls back to the Wagtail edit URL.

## Moving from reusable-frontend-components

Replace the prefix `reusable_frontend_components/` with `cjkcms/snippets/`
in the three include paths. The original filenames and trigger attribute
are unchanged. Replace the old popup and its triggers together. Remove any
`model` argument from edit includes, since Wagtail resolves the object type.
Move project styles to the new `.cjkcms-edit`, `.cjkcms-share-links` and
`.cjkcms-share-popup` selectors as needed.

The two packages use separate template paths, so you can migrate one site at a
time. The CMS includes require neither `django-social-share` nor
`wagtail-public-persons`. Check for direct use of those apps and the old
`edit-button-tags` filters before removing dependencies.
