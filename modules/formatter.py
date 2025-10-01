import re

def markdown_to_html(md_text):
    md_text = re.sub(r"^🔎 (.*)$", r"<h2>🔎 \1</h2>", md_text, flags=re.MULTILINE)
    md_text = re.sub(r"^\*\*(.+?)\*\*$", r"<h3>\1</h3>", md_text, flags=re.MULTILINE)

    # Convert bold
    md_text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", md_text)

    # convert bullet points
    lines = []
    in_list = False
    for line in md_text.splitlines():
        if line.strip().startswith("* "):
            if not in_list:
                lines.append("<ul>")
                in_list = True
            lines.append(f"<li>{line.strip()[2:]}</li>")
        else:
            if in_list:
                lines.append("</ul>")
                in_list = False
            if line.strip():
                lines.append(f"<p>{line.strip()}</p>")  # wrap normal text in <p>
    
    if in_list:
        lines.append("</ul>")

    return "\n".join(lines)

def wrap_html(content: str) -> str:
    return f"""
    <html>
    <head>
      <style>
        body {{
          font-family: Arial, sans-serif;
          line-height: 1.6;
          background: #f9f9f9;
          color: #333;
        }}
        h2 {{
          color: #2c3e50;
        }}
        h3 {{
          margin-top: 15px;
          color: #34495e;
        }}
        ul {{
          margin: 5px 0 15px 20px;
        }}
        li {{
          margin-bottom: 6px;
        }}
      </style>
    </head>
    <body>
        <div style="max-width:600px;margin:20px auto;padding:20px;background:#fff;border-radius:8px;box-shadow:0 2px 6px rgba(0,0,0,0.1);">
            {content}
        </div>
    </body>
    </html>
    """

