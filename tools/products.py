"""Every product the store sells, for the kit pages, the free guide page, the bundle page and the Courses menu.

Copy follows the approved Gumroad listings (Store and emails kit, Dec 14). Each slug matches its Gumroad link:
https://<store>.gumroad.com/l/<slug>. Set GUMROAD in tools/build.py once the store is live; until then every
Buy button goes to /coming-soon/.

AI for Marketing keeps its own hand-made page (tools/pages/ai-for-marketing.html); it is listed here for the menu,
the bundle and the courses page only."""

# slug, menu name, menu line, hexagon color (teal, blue or pink), price
MENU = [
    ('ai-for-marketing', 'AI for Marketing', 'Posts, emails and ads with AI', 'teal', 97),
    ('ai-beginner', 'AI Beginner Kit', 'Seven AI tools in plain English', 'blue', 47),
    ('start-a-business', 'Start a Business with AI', 'Test, name, price and launch', 'pink', 97),
    ('build-your-website', 'Build Your Website with AI', 'Plan, write, build, get found', 'teal', 97),
    ('top-100-prompts', 'Top 100 Prompts', 'The toolbox for new businesses', 'blue', 47),
    ('complete-bundle', 'The Complete Bundle', 'Every course, $88 off', 'pink', 297),
]

# hex: the three level colors on each page, in order. arc: Arc pose in /assets/.
KITS = {
'ai-beginner': dict(
    name='AI Beginner Kit', price=47, arc='stands',
    title='AI Beginner Kit: Seven AI Tools in Plain English',
    desc='A hands-on, plain-English tour of the seven AI tools people use most. Use each one for something real, then build your first AI assistant.',
    lead='A plain-English tour of ChatGPT, Claude, Gemini, Grok, Microsoft Copilot, Perplexity and Meta&rsquo;s Muse. You use every one of them for something real, then build your first AI assistant.',
    facts=['19 lessons', '40+ prompts', '7 tools', 'Works on free plans'],
    stats=[('19', 'lessons'), ('40+', 'prompts'), ('7', 'tools')],
    prompt='Explain the difference between ChatGPT, Claude and Perplexity like I run a small bakery.',
    levels=[
        ('Learn the tools', 'Know which AI to open for which job.', ['The three kinds of AI, in six minutes', 'One lesson per tool, with real tasks', 'A cheat sheet for which tool does what']),
        ('Ask well', 'Get a good answer on the first or second try.', ['The five-part prompt formula', 'Follow-ups that fix a weak answer', '12 ready-made starters for life and work']),
        ('Make it yours', 'Turn what you learned into a habit.', ['A taste test across three tools', 'Build an assistant for a job you do every week', 'Your first AI &ldquo;machine&rdquo;']),
    ],
    syllabus=[
        ('Start here', ['The three kinds of AI: chat, research and agents']),
        ('The big seven', ['ChatGPT', 'Claude', 'Gemini', 'Grok', 'Microsoft Copilot', 'Perplexity', 'Meta&rsquo;s Muse']),
        ('Talk to AI like a pro', ['The five-part prompt formula', 'Follow-ups and 12 ready-made starters', 'Use AI safely: facts, privacy, staying in charge']),
        ('Your first project', ['Your cheat sheet', 'A taste test across three tools', 'Your first assistant and AI machine']),
    ],
    syllabus_note='19 short lessons, 5 to 20 minutes each. Most people finish in a week or two of short sessions.',
    get=['All 19 lessons and 40+ prompts', 'A prompt builder, quizzes and checklists', 'Worked examples from Mia, our example business owner', 'A certificate when you finish'],
    need='A computer or phone and free accounts with the tools. Every lesson works on free plans.',
    faq=[
        ('Do I need to pay for AI tools?', 'No. Free plans cover every lesson. The optional scheduled &ldquo;machine&rdquo; in the final project uses a paid Claude plan, and there&rsquo;s a free way to do it by hand.'),
        ('Is it for complete beginners?', 'Yes. It&rsquo;s written for people who have never used AI, or tried ChatGPT once or twice and never made it a habit. No tech background needed.'),
        ('How do I get it?', 'You download one interactive file that opens in your web browser. Fill in your profile once and every prompt fills itself in. Your progress saves as you go.'),
        ('What if it&rsquo;s not for me?', 'Ask within 14 days for a full refund. Just tell us what didn&rsquo;t work.'),
    ]),
'start-a-business': dict(
    name='Start a Business with AI', price=97, arc='presents',
    title='Start a Business with AI Course',
    desc='Use AI as your skeptic, brand designer, strategist and salesperson. Test the idea, name it, price it, find your first customers, then automate the busywork.',
    lead='Use AI as your skeptic, brand designer, strategist and salesperson. Test the idea, name it, price it and find your first customers, then put the busywork on a schedule.',
    facts=['23 lessons', '5 parts', '14-day launch sprint', 'Certificate'],
    stats=[('23', 'lessons'), ('5', 'parts'), ('14', 'day sprint')],
    prompt='Act as a tough investor. Here&rsquo;s my business idea. Give me the five reasons it could fail.',
    levels=[
        ('Ask', 'Test the idea before you spend a dollar.', ['The idea interview and a tough-investor skeptic', 'Market, competitor and customer research', '30 name ideas, a voice guide and your pitch']),
        ('Plan', 'Know your numbers and your first customers.', ['A one-page plan and a price checker', 'Break-even and a 12-month forecast', 'Your warm list, launch posts and follow-ups']),
        ('Automate', 'Hand the busywork to AI.', ['Weekly scheduled briefings and follow-ups', 'An optional customer pipeline built with Codex', 'No coding background needed']),
    ],
    syllabus=[
        ('Part 1: Test the idea', ['The idea interview', 'The skeptic', 'Market and competitors', 'Your ideal customer', 'Talk to 5 real people']),
        ('Part 2: Name and brand', ['30 names in 5 styles', 'Your voice guide', 'A simple look and your pitch']),
        ('Part 3: Plan and money', ['A one-page plan', 'Pricing and break-even', 'A 12-month forecast', 'Questions for an accountant and a lawyer']),
        ('Part 4: First customers', ['Your warm list', 'Where your customers hang out', 'Launch posts, follow-ups and reviews']),
        ('Part 5: The business machine', ['Weekly briefings on a schedule', 'Optional: a customer pipeline with Codex', 'The 14-day launch sprint']),
    ],
    syllabus_note='Follow Mia as she starts Sunny Paws, a (fictional) mobile dog-grooming business, from idea to first customers.',
    get=['All 23 lessons with prompts that fill in your details', 'Built-in price and break-even calculators', 'A 14-day launch sprint, about an hour a day', 'A certificate when you finish'],
    need='Free Claude or ChatGPT accounts cover Parts 1 to 4. Part 5 uses a paid Claude plan, and the optional Codex build a paid ChatGPT plan.',
    faq=[
        ('Is this legal or tax advice?', 'No. The course helps you think, plan and get moving, and tells you what to ask a professional about forming the business, licenses and taxes.'),
        ('Can I do it with a full-time job?', 'Yes. It asks how many hours a week you have and plans around them.'),
        ('I don&rsquo;t have an idea yet. Is it still for me?', 'Yes. The idea interview helps you find one that fits your skills, your time and your budget.'),
        ('What if it&rsquo;s not for me?', 'Ask within 14 days for a full refund. Just tell us what didn&rsquo;t work.'),
    ]),
'build-your-website': dict(
    name='Build Your Website with AI', price=97, arc='laptop',
    title='Build Your Website with AI Course',
    desc='Plan, write and build your website with AI, get found by Google and AI assistants, then set up checkups that keep it improving.',
    lead='Plan it, write it, build it and get found by Google and AI assistants. Then set up monthly checkups that keep your site improving. Works with whatever platform you use.',
    facts=['20 lessons', '5 parts', '3-day launch sprint', 'Any platform'],
    stats=[('20', 'lessons'), ('5', 'parts'), ('3', 'day sprint')],
    prompt='Here&rsquo;s my business. Plan a five-page website where every page has one clear job.',
    levels=[
        ('Plan and write', 'Every page gets a job and the words to do it.', ['Pick your platform in 10 minutes', 'A site map and a competitor review', 'Home, about, services and FAQ, written with AI']),
        ('Get found', 'Show up in Google and in AI answers.', ['Page titles, descriptions and structured data', 'Your Google Business Profile', 'A monthly AI visibility test']),
        ('Build and automate', 'Keep the site getting better on its own.', ['Monthly scheduled checkups', 'An optional custom site built with Codex', 'No coding background needed']),
    ],
    syllabus=[
        ('Part 1: Pick your platform', ['Squarespace, Wix, WordPress or a custom site']),
        ('Part 2: Plan the pages', ['Your site map', 'A competitor review', 'The visitor journey and content checklist']),
        ('Part 3: Write every page', ['Home and about', 'Services and FAQ', 'The finishing pieces and a tough-editor pass']),
        ('Part 4: Get found', ['Titles, descriptions and structured data', 'Google Business Profile', 'Getting mentioned and the AI visibility test']),
        ('Part 5: The website machine', ['Monthly checkups on a schedule', 'Optional: a custom site with Codex', 'The 3-day launch sprint and checklist']),
    ],
    syllabus_note='Follow Mia&rsquo;s site for Sunny Paws, a (fictional) Spokane dog groomer, from a tired three-page site to one that books.',
    get=['All 20 lessons with prompts that fill in your details', 'Launch-day and Google Business Profile checklists', 'A 3-day launch sprint', 'A certificate when you finish'],
    need='Free Claude or ChatGPT accounts cover Parts 1 to 4. Part 5 uses a paid Claude plan, and the optional Codex build a paid ChatGPT plan.',
    faq=[
        ('I already have a website. Is this still for me?', 'Yes. Most of the course is planning and writing, which works on any platform.'),
        ('Do I need to code?', 'No. The custom-site option walks you through every step in plain English.'),
        ('How fast will I show up in Google or ChatGPT?', 'It takes time. The course shows you how to improve steadily and check every month. Nobody can promise rankings.'),
        ('What if it&rsquo;s not for me?', 'Ask within 14 days for a full refund. Just tell us what didn&rsquo;t work.'),
    ]),
'top-100-prompts': dict(
    name='Top 100 Prompts', price=47, arc='hands-up', buy='Buy the prompts',
    title='Top 100 Prompts for Starting a Business',
    desc='The 100 prompts we&rsquo;d hand a friend starting a business tomorrow. Every one fills in your details, and the last ten run themselves on a schedule.',
    lead='The 100 prompts we&rsquo;d hand a friend starting a business tomorrow. Every one fills in your business details, works in any AI chat tool, and the last ten run themselves on a schedule.',
    facts=['100 prompts', '6 sections', '10 scheduled', 'Any AI tool'],
    stats=[('100', 'prompts'), ('6', 'sections'), ('10', 'scheduled')],
    prompt='Give me five prices for my service, and who each price is for.',
    levels=[
        ('Find your path', 'Know which prompts to run first.', ['A quick-path picker for where you are', 'A one-hour version: 5 prompts, start to first message', 'Search across all 100']),
        ('Run the prompts', 'The right prompt for every job.', ['Testing the idea and naming it', 'Pricing and first customers', 'Copy into ChatGPT, Claude, Gemini, Grok or Copilot']),
        ('Put them on a schedule', 'Ten prompts that run themselves.', ['A Monday briefing', 'A follow-up machine', 'Run them by hand on any free plan']),
    ],
    syllabus=[
        ('Start here', ['Your quick path: the 5 prompts to run first', 'The one-hour version']),
        ('The 100 prompts', ['Test the idea', 'Name and brand', 'Plan and price', 'First customers', 'Run the business']),
        ('Put it on a schedule', ['10 prompts written as scheduled tasks', 'Your personal playbook of saved prompts']),
    ],
    syllabus_note='The toolbox to go with Start a Business with AI. The course teaches step by step; this is the prompt you grab when you need it.',
    get=['100 prompts in 6 sections that fill in your details', 'A quick-path picker and a one-hour version', '10 prompts written as scheduled tasks', 'A certificate when you&rsquo;ve put them to work'],
    need='Any free AI chat tool. The 10 scheduled prompts run on their own with a paid Claude plan, or you can run them by hand.',
    faq=[
        ('How is this different from Start a Business with AI?', 'The course teaches you step by step with examples. This is the toolbox: 100 prompts you can grab when you need them. They work well together.'),
        ('Do the prompts work in any AI tool?', 'Yes. ChatGPT, Claude, Gemini, Grok and Copilot all work.'),
        ('What if it&rsquo;s not for me?', 'Ask within 14 days for a full refund. Just tell us what didn&rsquo;t work.'),
    ]),
}

FREE = dict(
    name='Your First 7 Days with AI',
    desc='A free 7-day guide to start using AI for real: one small task a day, about 15 minutes each, with a ready-to-copy prompt for every day.',
    lead='Seven days, one small real task a day, about 15 minutes each. Every day comes with a prompt to copy, and by the end of the week opening AI is a habit, not a mystery.',
    facts=['7 days', '15 minutes a day', 'Free AI tools', 'Certificate'],
    days=[('Solve a real problem', 'Hand AI something from your actual to-do list.'),
          ('Teach AI who you are', 'So every answer fits you.'),
          ('Write the message you&rsquo;ve been putting off', 'Draft it with AI, then make it yours.'),
          ('Use your camera and voice', 'Ask about anything around you, from your phone.'),
          ('Research with sources', 'And learn how to check them.'),
          ('Get a patient tutor', 'Have AI teach you something step by step.'),
          ('Build your first AI &ldquo;machine&rdquo;', 'A Weekly Reset you run every Sunday.')],
    faq=[
        ('Is it really free?', 'Yes. Enter your email and the guide is yours.'),
        ('Will you email me?', 'Yes, one short email a day for the seven days, each with that day&rsquo;s task. Unsubscribe anytime.'),
        ('Which AI tool should I use?', 'Pick Claude or ChatGPT and don&rsquo;t look back. The guide helps you choose, and every day works on the free plans.'),
        ('How long does it take?', 'About 15 minutes a day.'),
    ])

BUNDLE = dict(
    name='The Complete Bundle', price=297,
    desc='All four AI courses plus the Top 100 Prompts for $297, instead of $385 bought one at a time. Learn AI by using it on your marketing, your business, your website and your day.',
    lead='All four AI courses plus the Top 100 Prompts, for $297 instead of $385 bought one at a time. Every kit shares one business profile, so you type your details once.',
    faq=[
        ('Where should I start?', 'New to AI? Start with the AI Beginner Kit. Already using it? Go straight to the course that matches what you need this month.'),
        ('Can I buy it for my team?', 'Yes. One person can work through every kit, or send us a note and we&rsquo;ll set it up for a whole team.'),
        ('Can I upgrade if I already bought one kit?', 'Yes. Send us a note and we&rsquo;ll sort it out.'),
        ('Do the courses need paid AI tools?', 'Most lessons work on free plans. The automation and build lessons say when a paid Claude or ChatGPT plan is needed.'),
        ('What if it&rsquo;s not for me?', 'Ask within 14 days for a full refund. Just tell us what didn&rsquo;t work.'),
    ])
