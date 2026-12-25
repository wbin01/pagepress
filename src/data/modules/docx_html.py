#!/usr/bin/env python3
import re

from pathlib import Path
from markdown import markdown

from .docx_parse import DocxParse
from .svg_icon_to_html import SvgIconToHTML

HTML_START = """
<!DOCTYPE html>
<html>
 <head>
  <title>#TITLE</title>
  <meta charset="utf-8">
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.*
min.css" rel="stylesheet" integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYm*
Dr5pNlyT2bRjXh0JMhjY6hW+ALEwIH" crossorigin="anonymous">
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.*
bundle.min.js" integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9*
GkcIdslK1eN7N6jIeHz" crossorigin="anonymous"></script>
  <style>
  </style>
 </head>
 <body>
"""

MODAL_START = """
  <!-- Modal #MODAL_ID -->
  <div class="modal fade modal-text" id="modal#MODAL_ID" tabindex="-1" *
aria-labelledby="#idLabel" aria-hidden="true" data-bs-theme="read">
   <div class="modal-dialog modal-lg modal-dialog-scrollable">
    <div class="modal-content">
     <div class="modal-body p-0 m-0">
      <div class="px-2 mt-2">
"""

MODAL_END = """
      </div>
      <div class="p-0 m-1">
       <div class="d-grid gap-2 d-flex justify-content-end">
        <button type="button" class="btn btn-outline-danger m-2 btn-sm border *
border-0" data-bs-dismiss="modal" aria-label="Close">
         #ICON_CLOSE
        </button>
       </div>
      </div>
     </div>
    </div>
   </div>
  </div>
"""

HTML_END = """
  <footer></footer>
 </body>
</html>
"""


class DocxHTML(object):
    """..."""
    def __init__(self, path: str, img_base64: bool = True) -> None:
        """..."""
        self._path = Path(path)
        self._parser = DocxParse(path, img_base64)
        self._map = self._get_map()

        self._icon_close = SvgIconToHTML('close').html
        self._icon_book = SvgIconToHTML('book').html
        self._icon_plus_ref = SvgIconToHTML('plus-ref').html
        self._icon_index_content = SvgIconToHTML('index-content').html

        self._start = HTML_START
        self._end = HTML_END
        self._cover = ''
        self._cover_src = ''
        self._title = ''
        self._title_text = ''
        self._content_table_id = 0
        self._content_table_index = []
        self._body = self._set_body()
        self._modals = self._set_modals()
        self._html = ''

    @property
    def body(self) -> str:
        """..."""
        return self._body

    @body.setter
    def body(self, body: str) -> None:
        """..."""
        self._body = body

    @property
    def cover(self) -> str:
        """..."""
        return self._cover

    @cover.setter
    def cover(self, cover: str) -> None:
        """..."""
        self._cover = cover

    @property
    def cover_src(self) -> str:
        """..."""
        return self._cover_src

    @cover_src.setter
    def cover_src(self, src: str) -> None:
        """..."""
        self._cover_src = src

    @property
    def end(self) -> str:
        """..."""
        return self._end

    @end.setter
    def end(self, end: str) -> None:
        self._end = end

    @property
    def html(self) -> str:
        """..."""
        html = self._start
        html += self._cover
        html += self._title
        html += self._body
        html += self._modals
        html += self._end
        self._html = html.replace('*\n', '').strip()
        return self._html

    @property
    def path(self) -> Path:
        """..."""
        return self._path

    @property
    def start(self) -> str: 
        return self._start

    @start.setter
    def start(self, start: str) -> None:
        self._start = start

    @property
    def title(self) -> str:
        """..."""
        return self._title

    @title.setter
    def title(self, title: str) -> None:
        """..."""
        self._title = title

    @property
    def title_text(self) -> str:
        """..."""
        return self._title_text

    @title_text.setter
    def title_text(self, text: str) -> None:
        """..."""
        self._title_text = text

    def save(self, path: str = '', html: str = None) -> None:
        """..."""
        if isinstance(path, Path): path = path.as_posix()
        if not path:
            path = self._parser.path

        path = path.replace('.docx', '.html')
        html = html if html else self._html

        if not html:
            if not self._html: html = self.html

        with open(path, 'w') as f:
            f.write(html)

    @staticmethod
    def _blockquote_style(text: str) -> str:
        txt = text.replace('- (', '-(').replace('”(', '-(').replace('” (', '-('
            ).replace('  - (', '-(').replace('  -(', '-(').split('-(')

        ref = ''
        if len(txt) > 1:
            ref = txt[-1]
            text = ''.join(txt[:-1])

        text = text.replace('>“', '>').replace('> “', '>').strip(
            ).rstrip('”.').rstrip('”')
        
        if ref:
            text += '</blockquote>'
            ref = ref.replace('\n', '').replace('</blockquote>', '').strip()
            ref = f'{ref.lstrip('-').lstrip('(').rstrip(')')}'

        pd = '20px' if ref else '0px'
        # ini = (
        #     '<blockquote '
        #     f'style="position:relative;padding:{pd} 20px 0px 20px;">'
        #     '<span style="font-size:50px;opacity:25%;position:absolute;'
        #     'top:0px;left:0px;">“</span>'
        #     '<span style="position:absolute;left:5px;top:-5px;" '
        #     f'class="quote-ref">{ref}</span>')
        # end = (
        #     '<span style="font-size:50px;opacity:25%;position:absolute;'
        #     'right:0px;bottom:-40px;">”</span></blockquote>')

        ini = (
            '<blockquote '
            f'style="position:relative;padding:0px 20px {pd} 20px;">'
            '<span style="font-size:50px;opacity:25%;position:absolute;'
            'top:-20px;left:0px;">“</span>')
        end = (
            '<span style="font-size:50px;opacity:25%;position:absolute;'
            'right:0px;bottom:-35px;">”</span>'
            '<span style="position:absolute;right:30px;bottom:0px;" '
            f'class="quote-ref">{ref}</span></blockquote>')

        text = text.replace('<blockquote>', ini).replace('</blockquote>', end)

        return text

    @staticmethod
    def _markdown_to_html(text: str) -> str:
        details = re.findall(r'<p>&gt;[^&]+&lt;</p>', text)
        if details:
            for detail in details:
                open_ = ''
                summary = content = ''
                header = re.findall(r'<p>&gt;[^<]+</p>', detail)
                if header:
                    content = detail.replace(header[0], '')
                    content = content.replace('&gt;', '').replace('&lt;', '')

                    summary = header[0].replace('<p>', '').replace('</p>', '')
                    summary = summary.replace('&gt;', '').replace('&lt;', '')
                    if summary.strip().startswith('*'):
                        open_ = '_OPEN'
                        summary = summary.strip().strip('*').strip()
                
                text = text.replace(
                    detail,
                    f'!DETAIL{open_}!SUMMARY{summary}SUMMARY!{content}DETAIL!')

        verses = re.findall(r'v\d+ ', text)
        if verses:
            for verse in verses:
                text = text.replace(verse, f'!VERSE{verse[1:]}VERSE!')

        text = text.replace('<p>', '').replace('</p>', '\n')
        text = markdown(text).replace(
            '!DETAIL_OPEN', f'\n<details open>\n').replace(
            '!DETAIL', f'\n<details>\n').replace(
            'DETAIL!', '\n</details>\n').replace(
            '!SUMMARY', '\n<summary>').replace(
            'SUMMARY!', '</summary>\n').replace(
            '!VERSE', '<small class="verse">\n').replace(
            'VERSE!', '</small>')

        return f'\n{text}\n'

    def _mount_content_table_index(self) -> str:
        content = ''
        s = 'style="margin:0px;padding:0px;font-size:14pt;text-decoration:none;" '

        for item in self._content_table_index:
            h_num = item[0]
            ns = s
            for n in range(7):
                if item[1].endswith(str(n)):
                    ns = s.replace('margin:0px;', f'margin:0px 0px 0px {n*5}px;')
                h_num = h_num.replace(
                    f'<h{n}', f'<p {ns}><a href="#{item[2]}" {ns}').replace(
                    f'</h{n}', '</a></p')

            content += f'{h_num}\n'

        return f"""
          <nav 
          style="display:block;position:sticky;margin:0px;margin-left:auto;
          top:20px;right:0px;z-index:10000;">
            <button 
            class="btn bg-body border shadow-sm" type="button" 
            data-bs-toggle="offcanvas" data-bs-target="#contentTableIndex" 
            aria-controls="contentTableIndex" aria-label="Toggle navigation">
              {self._icon_index_content}
            </button>

            <div {s}
            class="offcanvas offcanvas-end" tabindex="-1" 
            id="contentTableIndex" aria-labelledby="offcanvasNavbarLabel">

              <div class="offcanvas-header">
                <button type="button" class="btn-close" 
                data-bs-dismiss="offcanvas" aria-label="Close">
                </button>
              </div>

              <div class="offcanvas-body" {s}>

                {content}

              </div>
            </div>
          </nav>
        """

    def _set_body(self) -> str:
        # body = ' <main>\n <article>\n\n'
        body = ''
        for line in self._parser.parse['document']:
            # if line.type not in self._map:
            #     continue

            tag_start = '  <' + self._map[line.type]

            if line.classes:
                tag_start += f' class="{' '.join(line.classes)}"'

            if line.properties:
                for key, value in line.properties.items():
                    tag_start += f' {key}="{value}"'

            if line.styles:
                tag_start += ' style="'
                for key, value in line.styles.items():
                    tag_start += f'{key}: {value}; '
                tag_start += '"'
            tag_start = tag_start.replace(' style=""', '')

            tag_start += '>'
            content = self._set_body_runs(line)
            tag_end = f'</{self._map[line.type]}>\n'

            tag = tag_start + content + tag_end

            if len(line.runs) == 1 and line.runs[0].type == 'Image':
                # tag = '  ' + content
                if not self._title and not self._cover:
                    self._cover, tag = content, ''

            if line.type == 'Title' and not self._title:
                self._title, tag = tag, ''

            elif line.type == 'Quote':
                tag = self._blockquote_style(tag)

            elif 'Heading' in line.type:
                self._content_table_id += 1
                id_ = f'heading{self._content_table_id}'

                for num in range(7):
                    if f'<h{num}' in tag:
                        tag_clean = tag
                        tag = tag.replace(f'<h{num}', f'<h{num} id="{id_}"')
                        break

                self._content_table_index.append((tag_clean, line.type, id_))

            body += tag.replace(' "', '"')

        index = self._mount_content_table_index()
        body = (
            ' <main style="position:relative;display:flex;'
            'flex-direction:column;align-items:flex-end;">\n ' + 
            index + '<article style="align-self:stretch;">\n\n' + 
            body + '\n </article>\n </main>\n <!-- Content end-->\n')

        return body

    def _set_body_runs(self, line) -> str:
        content = ''
        text = ''
        for run in line.runs:
            text += run.text
            txt = run.text

            tag_start = ''
            for tag in run.tags:
                tag_start += '<' + tag['tag']
                tag_start += ''.join(
                    [f' {key}="{value}"' for key, value in tag.items()
                    if key != 'tag'])
                tag_start += '>'

                if 'comment-button' in tag.values():
                    if run.text == 'book':
                        txt = self._icon_book
                    elif run.text == '+':
                        txt = self._icon_plus_ref

                    tag_start = tag_start.replace(
                        'comment-button',
                        'comment-button text-decoration-none d-print-none')

            content += tag_start + txt

            if run.type == 'Image':
                src = run.properties['src']
                width = run.properties['width']
                height = run.properties['height']

                line_align = ' '.join(
                    [x for x in line.classes if x.startswith('text-')])
                if line_align: line_align = ' ' + line_align

                class_ = ''
                if run.classes:
                    class_ = f'class="{' '.join(run.classes)}{line_align}"'
                elif line_align:
                    class_ = f'class="{line_align}"'
                if class_: class_ = ' ' + class_

                img = f'width="{width}" height="{height}" src="{src}"'
                content += f'<figure{class_}><img {img}{class_}></figure>'

                if not self._cover and not self._title:
                    self._cover_src = src

            elif run.type == 'Draw':
                pass

            tag_end = ''
            for tag in run.tags:
                tag_end += f'</{tag['tag']}>'

            content += tag_end

        if line.type == 'Title' and not self._title_text:
            self._title_text = text

        return content

    def _set_modals(self) -> str:
        modals = ''
        for line in self._parser.parse['comments']:
            if not line.properties:
                continue

            tag_start = MODAL_START.replace('#MODAL_ID', line.properties['id'])

            text = ''
            for run in line.runs:
                text += f'<p>{run.text}</p>'
            text = self._markdown_to_html(text).replace('\n', '\n       ')

            tag_end = MODAL_END.replace('#ICON_CLOSE', self._icon_close)

            tag = tag_start + text + tag_end
            modals += tag.replace(' "', '"')
        
        return modals

    @staticmethod
    def _get_map():
        tags_map = {f'Heading {x}': f'h{x}' for x in range(1, 10)}
        tags_map.update({
            'Quote': 'blockquote', 'Paragraph': 'p', 'Title': 'h1',
            'Comment': 'div', 'List': 'li',
            })
        return tags_map

if __name__ == '__main__':
    html = DocxHTML('~/doc.docx', img_base64=True)
    html.save()
