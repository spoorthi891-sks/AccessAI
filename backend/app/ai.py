def recommend(issue: dict):
    rule = issue.get('rule_id','')
    nodes = issue.get('nodes') or [{}]
    html = nodes[0].get('html','')
    if rule in ('image-alt','input-image-alt'):
        code='<img src="your-image.jpg" alt="Concise description of the image content">'
        explanation='The image does not have meaningful alternative text. Screen reader users need a concise text description.'
        correction='Add a meaningful alt attribute. Use alt="" for decorative images.'
    elif 'color-contrast' in rule:
        code='color: #172033; /* text */\nbackground-color: #FFFFFF;'
        explanation='The foreground and background colours do not provide enough contrast.'
        correction='Choose a tested pair meeting WCAG contrast requirements (4.5:1 for normal text).'
    elif 'label' in rule:
        code='<label for="email">Email address</label>\n<input id="email" name="email" type="email">'
        explanation='The form control has no unambiguous accessible name.'
        correction='Associate a visible label using a matching for/id pair.'
    elif 'button-name' in rule:
        code='<button type="button">Save changes</button>'
        explanation='The button does not expose a usable accessible name.'
        correction='Use visible text or an aria-label that describes the action.'
    elif 'heading' in rule:
        code='<h1>Page title</h1>\n<h2>Section title</h2>'
        explanation='The heading structure may prevent users from understanding page hierarchy.'
        correction='Use logical heading levels without skipping levels.'
    elif 'aria' in rule:
        code='<button type="button" aria-expanded="false" aria-controls="menu">Menu</button>'
        explanation='An ARIA attribute or relationship is invalid or incomplete.'
        correction='Correct the ARIA role, state, property or unique identifier.'
    else:
        code='<!-- Review the affected element and apply axe-core guidance -->'
        explanation=issue.get('description','A detected accessibility rule requires developer review.')
        correction=issue.get('help_text','Follow the linked WCAG guidance and test the corrected page.')
    return {'source':'rule-based','problem':issue.get('title','Accessibility violation'),'explanation':explanation,'impact':issue.get('description',''),'correction':correction,'code':code,'affected_html':html,'disclaimer':'Rule-based suggestion; review and test before applying.'}
