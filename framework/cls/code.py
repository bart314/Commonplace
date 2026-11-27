import markdown
from bs4 import BeautifulSoup
from pathlib import Path
from . import loaded_data
from . import video_extension

def get_image(title):
    image = f'{title.replace(' ', '-').lower()}.jpeg'

    check = Path(f'site/imgs/{image}')
    if check.exists():
        return f'imgs/{image}'
    else:
        return None

def create_index(week, index_contents):
    with open('framework/templates/week/index.tpl.html', 'r') as f:
        page = f.read()
    index_tiles = ''.join([create_index_tile(x) for x in index_contents])
    page = page.replace('{{index_tiles}}', index_tiles)
    
    with open(f'src/weeks/week-{week}/index.md', 'r') as md:
        html = markdown.markdown(md.read())

    index_image = '../../assets/images/week-one.svg'

    page = page.replace('{{weeknummer}}', str(week))
    page = page.replace('{{titel}}', loaded_data['weeks'][f'week{week}']['titel'])
    page = page.replace('{{content}}', html)
    page = page.replace('{{index_image}}', index_image)
    return page


def create_index_tile(contents, in_week=True):
    page_type, page_link, page_title, page_intro = contents
    assets_link = '../../' if in_week else ''
    tile_image = f'{page_title.replace(' ', '-').lower()}.jpeg'

    check = Path(f'site/imgs/{tile_image}')
    if check.exists():
        tile_image = f'{assets_link}imgs/{tile_image}'
    else:
        tile_image = f'{assets_link}assets/images/{page_type}.svg'

    with open('framework/templates/tile.tpl.html', 'r') as f:
        tile = f.read()

    # Dit zou toch makkelijker moeten kunnen met een loopje en
    # string-interpolation, maar ik gebruik accolades voor de 
    # templates en ik heb nu geen zin om uit te zoeken hoe ik
    # dat kan escapen. Dus maar even zo.
    tile = tile.replace('{{assets_link}}', assets_link)
    tile = tile.replace('{{page_link}}', page_link)
    tile = tile.replace('{{page_type}}', page_type)
    tile = tile.replace('{{page_title}}', page_title)
    tile = tile.replace('{{page_intro}}', page_intro)
    tile = tile.replace('{{tile_image}}', tile_image)
    return tile

def create_main_index(legal_contents):
    with open('framework/templates/index.tpl.html', 'r') as f:
        template = f.read()
    with open('src/index.md') as md:
        html = markdown.markdown(md.read())
    
    soup = BeautifulSoup(html, "html.parser")
    title = soup.find("h1", recursive=False)
    intro = title.find_next_sibling("p") if title else None

    items = soup.find_all('h2', recursive=False)
    contents = []
    for idx in range(len(items)):
        contents.append([f'week-{idx+1}', f'weeks/week-{idx+1}/index', items[idx].get_text(), items[idx].find_next_sibling("p").get_text()])

    index_tiles = ''.join(create_index_tile(x, in_week=False) for x in contents)
    legal_tiles = ''.join(create_index_tile(x) for x in legal_contents)

    template = template.replace('{{page_title}}', title.get_text())
    template = template.replace('{{page_intro}}', intro.get_text())
    template = template.replace('{{index_tiles}}', index_tiles)
    template = template.replace('{{legal_tiles}}', legal_tiles)
    return template


def create_page(template_source, page_source, parent_dir):
    with open(template_source, 'r') as f:
        page = f.read()
    
    with open(page_source, 'r') as md:
        html = markdown.markdown(
            md.read(), 
            extensions=[
                'pymdownx.tabbed', 
                'markdown_captions',
                video_extension.VideoExtension()
            ]
        )

    soup = BeautifulSoup(html, "html.parser")
    title = soup.find("h1", recursive=False)
    intro = title.find_next_sibling("p") if title else None

    if title is None or intro is None:
        raise ValueError("Document must start with an H1 followed by a paragraph")
        
    title_content = title.get_text()
    intro_content = intro.get_text()
    page_image = get_image(title_content)
    if (page_image) is None:
        page_image = "../../assets/images/reading.svg"
    else:
        page_image = f'../../{page_image}'

    page = page.replace('{{title}}', title_content)
    page = page.replace('{{intro}}', intro_content)
    page = page.replace('{{parent_dir}}', parent_dir.replace('-', ' ').capitalize())
    title.decompose()
    intro.decompose()
    page = page.replace('{{content}}', soup.prettify())
    page = page.replace('{{page_image}}', page_image)
    
    return page, title_content, intro_content