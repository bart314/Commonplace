import markdown
from markdown.blockprocessors import BlockProcessor
from xml.etree import ElementTree as etree
import re


class VideoProcessor(BlockProcessor):

    RE = re.compile(r'^::: video\s*$')

    def test(self, parent, block):
        return bool(self.RE.match(block.split('\n')[0]))

    def run(self, parent, blocks):
        block = blocks.pop(0)
        lines = block.split('\n')

        if len(lines) < 3 or lines[-1].strip() != ':::':
            raise ValueError("Unclosed video directive")

        src = '\n'.join(lines[1:-1]).strip()

        figure = etree.SubElement(parent, 'figure')
        figure.set('class', 'video')

        video = etree.SubElement(figure, 'video')
        video.set('controls', '')
        video.set('playsinline', '')
        video.set('preload', 'metadata')

        source = etree.SubElement(video, 'source')
        source.set('src', src)
        source.set('type', 'video/mp4')


class VideoExtension(markdown.extensions.Extension):

    def extendMarkdown(self, md):
        md.parser.blockprocessors.register(
            VideoProcessor(md.parser),
            'video',
            175
        )


def makeExtension(**kwargs):
    return VideoExtension(**kwargs)