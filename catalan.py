"""YearCompass in Catalan: {the English in compass.py: the Catalan}. The booklet's text is from its own Catalan version
(yearcompass.com, ca-ES), licensed CC BY-NC-SA 4.0, with its typos fixed, put in the Catalan of Catalonia
(some of it was Valencian) and a few lines changed to suit a terminal."""

WORDS = {
    # ── the booklet ───────────────────────────────────────────────────
    "The past year": "El darrer any",
    "Going through your calendar": "Revisant el teu calendari",
    "Go through last year’s calendar week by week. If you see an important event, family gathering, friendly get-together "
    "or a significant project, write it down here.":
        "Revisa el calendari de l’any passat per setmanes. Si veus algun esdeveniment important, reencontres familiars, amb "
        "amics o un projecte important, anota’l aquí.",
    "This is what my last year was about": "D’això ha tractat el meu darrer any",
    "We live our lives through distinct but interconnected aspects. Take a look at the areas below and ask yourself what "
    "the significant events in each of them were. Write down your answers.":
        "Vivim la vida a través d’aspectes diversos però connectats entre ells. Observa les següents àrees i pregunta’t quins "
        "van ser els esdeveniments més importants en cada una d’elles. Escriu les respostes.",
    "Personal life, family": "Vida personal, família",
    "Career, studies": "Carrera, estudis",
    "Friends, community": "Amics, comunitat",
    "Relaxation, hobbies, creativity": "Relaxació, aficions, creativitat",
    "Physical health, fitness": "Salut física, aptitud física",
    "Mental health, self-knowledge": "Salut mental, autoconeixement",
    "Habits that define you": "Els hàbits que et defineixen",
    "A better tomorrow*": "Un demà millor*",
    "* What did you do this year to leave the world in a better shape than you found it?":
        "* Què has fet aquest any perquè el món estigui millor de com el vas trobar?",
    "Six sentences about my past year": "Sis frases sobre el meu darrer any",
    "The wisest decision I made...": "La decisió més sàvia que he pres...",
    "The biggest lesson I learned...": "La lliçó més gran que he après...",
    "The biggest risk I took...": "El risc més gran que he pres...",
    "The biggest surprise of the year...": "La sorpresa més gran de l’any...",
    "The most important thing I did for others...": "La cosa més important que he fet pels altres...",
    "The biggest thing I completed...": "El meu èxit més important...",
    "Six questions about my past year": "Sis preguntes sobre el meu darrer any",
    "What are you most proud of?": "De què estàs més orgullosa?",
    "Who are the three people who influenced you the most?": "Quines són les tres persones que més t’han influït?",
    "Who are the three people you influenced the most?": "Quines són les tres persones a qui més has influït?",
    "What were you not able to accomplish?": "Què no has estat capaç d’assolir?",
    "What is the best thing you have discovered about yourself?": "Què és el millor que has descobert sobre tu mateixa?",
    "What are you most grateful for?": "De què estàs més agraïda?",
    "The best moments": "Els millors moments",
    "Describe the greatest and most memorable, joyful moments from last year. Write them down here. How did you feel? Who "
    "was there with you? What were you doing? What kind of smells, sounds or tastes do you remember?":
        "Descriu els moments alegres més rellevants i memorables de l’any passat. Escriu-los aquí. Com et vas sentir? Qui hi "
        "havia amb tu? Què estaves fent? Quin tipus d’olors, sons o gustos recordes?",
    "Three of my biggest accomplishments": "Tres de les meves fites més grans",
    "List your three greatest accomplishments from last year here.": "Escriu les tres millors fites del darrer any.",
    "What did you do to achieve these?": "Què has fet per assolir-les?",
    "Who helped you achieve these successes? How?": "Qui t’ha ajudat a aconseguir aquestes fites? Com?",
    "Three of my biggest challenges": "Tres dels meus reptes més grans",
    "List your three biggest challenges from last year here.": "Escriu els tres reptes més importants del darrer any.",
    "Who or what helped you overcome these challenges?": "Qui o què t’ha ajudat a assolir aquests reptes?",
    "What have you learned about yourself by overcoming these challenges?":
        "Què has après de tu mateixa mentre superaves aquests reptes?",
    "Forgiveness": "Moment de perdonar",
    "Did anything happen during the past year that still needs to be forgiven? Deeds or words that made you feel bad? Or "
    "are you angry with yourself? Write it down here. Do yourself good by forgiving.*":
        "Ha passat alguna cosa durant el darrer any que encara s’ha de perdonar? Fets o paraules que t’han fet sentir malament? "
        "O estàs enfadada amb tu mateixa? Escriu-ho aquí. Fes-ho per tu mateixa i perdona el que hagis de perdonar.*",
    "* If you don’t feel ready to forgive yet, jot it down anyway. It can work wonders.":
        "* Si no estàs llesta per perdonar, escriu-ho de tota manera. Fer-ho ajuda.",
    "Letting go": "Moment de desfogar-se",
    "Is there anything else you need to say? Is there anything you have to let go of before you can start your next year? "
    "Write it down, then think about it and let it all go.":
        "Hi ha cap altra cosa que et cal dir? Hi ha cap cosa de la que t’hagis de desprendre abans de començar l’any? "
        "Escriu-la, després pensa-hi i desfes-te’n del tot.",
    "The past year in three words": "El darrer any en tres paraules",
    "Choose three words to define your past year.": "Escull les tres paraules que defineixen el teu darrer any.",
    "The book of my past year": "El llibre del meu darrer any",
    "A book or a movie was made about your past year. What title would you give it?":
        "S’ha fet un llibre o una pel·lícula sobre el teu últim any. Quin títol li donaries?",
    "Goodbye to your last year": "Adeu al teu darrer any",
    "If there is anything else left that you would like to write down, or there is anybody you would like to say goodbye "
    "to, do it now.":
        "Si et queda alguna cosa que t’agradaria escriure, o hi ha algú de qui t’agradaria acomiadar-te, fes-ho ara.",
    "You’re done with the past year.": "Has acabat amb el darrer any.",
    "You have just finished the first part.": "Has acabat la primera part.",
    "Take a deep breath.": "Respira profundament.",
    "Get some rest.": "Descansa una mica.",
    "The year ahead": "El proper any",
    "Dare to dream big": "Atreveix-te a somiar en gran",
    "What does the year ahead of you look like? Why will it be great? What would happen in an ideal world? Write, let go of "
    "your expectations and dare to dream.":
        "Com et sembla que serà el proper any? Idealment, què passarà? Per què serà fantàstic? Escriu, desferma la teva "
        "imaginació i atreveix-te a somiar.",
    "This is what my next year will be about": "D’això tractarà el meu proper any",
    "Take a look at the areas of your life and decide your goals for each of them for the next year. Put those goals on the "
    "page—this is the first step towards realizing them.":
        "Revisa les àrees de la teva vida i decideix els objectius de cada una per al proper any. Escriu els objectius a la "
        "pàgina—aquest és el primer pas per aconseguir-los.",
    "* What will you do next year to leave the world in a better shape than you found it?":
        "* Què faràs l’any que ve perquè el món estigui millor de com el vas trobar?",
    "Magical triplets for the year ahead": "Triples màgics pel proper any",
    "I will love these three things about myself.": "Aquestes són les tres coses que m’agradaran de mi mateixa.",
    "I am ready to let go of these three things.": "Estic llesta per desprendre’m d’aquestes tres coses.",
    "I want to achieve these three things the most.": "Aquestes són les tres coses que més desitjo aconseguir.",
    "These three people will be my pillars during rough times.":
        "Aquestes són les tres persones de qui puc dependre en moments difícils.",
    "I will dare to discover these three things.": "Aquestes són les tres coses que m’atreviré a descobrir.",
    "I will have the power to say no to these three things.": "Aquestes són les tres coses a les quals diré que no.",
    "I will make my surroundings cozy with these three things.": "Amb aquestes tres coses faré el meu entorn més acollidor.",
    "I will do these three things every morning.": "Aquestes són les tres coses que faré cada matí.",
    "I will pamper myself with these three things regularly.": "Em mimaré habitualment amb aquestes tres coses.",
    "I will visit these three places.": "Aquests són els tres llocs que visitaré.",
    "I will connect with my loved ones in these three ways.": "Connectaré amb la gent que m’estimo d’aquestes tres maneres.",
    "I will reward my successes with these three presents.": "Amb aquests tres regals premiaré els meus èxits.",
    "Six sentences about my next year": "Sis frases sobre el meu proper any",
    "This year I will not procrastinate any more over...": "Aquest any no tornaré a deixar per més tard...",
    "This year I will draw the most energy from...": "Aquest any agafaré energia de...",
    "This year, I will be bravest when...": "Aquest any seré més valenta quan...",
    "This year I will say yes when...": "Aquest any diré que sí quan...",
    "This year I advise myself to...": "El meu consell per a mi mateixa aquest any és...",
    "This year will be special for me because...": "Aquest any serà especial per mi per...",
    "My word for the year ahead": "La meva paraula pel proper any",
    "Pick a word to symbolise and define the year ahead. You can look at this word if you need some extra energy, so you "
    "remember not to give up your dreams.":
        "Tria una paraula per representar i definir l’any que ve. Rellegeix aquesta paraula si et cal una mica d’energia "
        "addicional per fer-te recordar que no has de renunciar als teus somnis.",
    "Secret wish": "Desig secret",
    "Unleash your mind. What is your secret wish for the next year?":
        "Desferma la teva fantasia. Quin és el teu desig secret pel proper any?",
    "Congratulations, you’ve just planned your year!": "Enhorabona, acabes d’organitzar-te l’any!",
    "Signature": "Signatura",
    "I believe anything is possible this year.": "Crec que aquest any qualsevol cosa és possible.",
    "signature": "signatura",
    "Date: {}": "Data: {}",
    "Made with love by an international team in Budapest, Hungary.": "Fet amb estima per un equip internacional a Budapest, Hongria.",
    "https://yearcompass.com/gb": "https://yearcompass.com/esca",
    "Do you like YearCompass? Share it with your friends! Help us help as many people as possible.":
        "T’agrada YearCompass? Comparteix-ho amb els teus amics! Ajuda’ns a ajudar un nombre més gran de persones.",
    "Should you discover any typos, grammatical mistakes, or any other problems,":
        "En cas de descobrir qualsevol tipus d’error de gramàtica o expressions",
    "be kind and drop us a line at the website above.": "fes-nos el favor i envia’ns un missatge a través del lloc web anterior.",
    "This work is licensed under a Creative Commons": "Aquesta obra té una llicència Creative Commons",
    "Attribution-NonCommercial-ShareAlike 4.0 International license.": "Attribution-NonCommercial-ShareAlike 4.0 International.",
    "(cc) BY NC SA": "(cc) BY NC SA",

    # ── welcome, get ready ────────────────────────────────────────────
    "Welcome": "Benvinguda, benvingut",
    "What is this?": "Què és això?",
    "It’s a YearCompass—your very own YearCompass, to be exact.": "És YearCompass—la teva brúixola per aquest any, per ser exactes.",
    "It is the YearCompass booklet, made for the terminal. It helps you reflect on the past year and plan the next one. "
    "With a set of carefully selected questions and exercises, YearCompass helps you uncover your patterns and design a "
    "great year for yourself.":
        "És el llibret YearCompass, fet per al terminal. T’ajuda a revisar l’últim any i planificar el proper. Mitjançant una "
        "sèrie de preguntes i exercicis triats amb cura, YearCompass t’ajuda a descobrir els teus patrons i dissenyar el teu "
        "any perfecte.",
    "The booklet has two distinct parts. The first half will help you review, learn from, and celebrate the year you’re "
    "leaving behind. The second half, on the other hand, is all about the future. You’ll be dreaming, planning, and "
    "preparing to get the most out of the new year.":
        "El llibret té dues parts diferents. La primera t’ajudarà a revisar, aprendre coses i celebrar l’any que deixes enrere. "
        "La segona, d’altra banda, és sobre el futur. Somniaràs, organitzaràs i prepararàs tot el que cal per aprofitar al "
        "màxim el proper any.",
    "What do I need to fill out the booklet?": "Què et cal per omplir el llibret?",
    "This terminal, your keyboard, a few hours of uninterrupted focus, and an open and honest mind. It saves as you type, "
    "so you can quit and come back whenever you like.":
        "Aquest terminal, el teu teclat, unes hores de concentració sense interrupció i una ment oberta i honesta. Es guarda "
        "mentre escrius, així que pots sortir i tornar quan vulguis.",
    "Can I do this in a group?": "Puc fer-ho en grup?",
    "Sure you can! Grab your friends and their laptops, and find a comfortable space. Everyone should fill out their own "
    "YearCompass, in their own terminal, but you can take breaks to discuss the exercises and share your thoughts and feelings.":
        "I tant que pots! Junta els amics i els seus portàtils i trobeu un lloc còmode. Tothom haurà d’omplir el seu "
        "YearCompass, al seu terminal, però podreu fer pauses per tractar els exercicis i compartir els vostres pensaments i "
        "sentiments.",
    "If you do this, please be mindful of your companions’ boundaries. Everyone should only share things they are "
    "comfortable with.":
        "Si ho fas, sigues, si us plau, conscient dels límits dels teus companys. Només s’han de compartir aquelles coses amb "
        "què estem còmodes.",
    "Get ready": "Prepara’t",
    "Arrive.": "Arriba.",
    "Prepare your tools and the space around you.": "Prepara les teves eines i l’espai del teu voltant.",
    "Close your eyes and take five deep breaths.": "Tanca els ulls i respira profundament cinc vegades.",
    "Let go of your expectations.": "Deixa de costat les teves expectatives.",
    "Start when you feel ready.": "Comença quan creguis.",

    # ── the app ───────────────────────────────────────────────────────
    " or ": " o ", "scroll": "desplaça", "move": "mou", "open": "obre", "pages": "pàgines", "archive": "arxiu", "next": "següent",
    "more": "més", "skip": "salta", "skip the breaths": "salta les respiracions", "start": "comença", "overview": "índex",
    "boxes": "caselles", "sign": "signa", "back": "enrere", "export": "exporta", "quit": "surt",
    "Overview": "Índex", "Archive": "Arxiu", "Export {}": "Exporta {}", "[read-only]": "[només lectura]", "{} of {}": "{} de {}",
    "Make the window a bit bigger": "Fes la finestra més gran",
    "signed {}": "signat el {}", "can’t be read": "no es pot llegir",
    "{} can’t be read. It’s been left alone.": "{} no es pot llegir. No s’ha tocat.",
    "Nothing’s written there yet.": "Encara no hi ha res escrit.",
    "Saved: {}": "Guardat: {}", "Not saved! {}": "No s’ha guardat! {}",
    "Markdown": "Markdown", "for notes apps": "per a aplicacions de notes",
    "Plain text": "Text sense format", "opens anywhere": "s’obre a tot arreu",
    "Web page": "Pàgina web", "to read, print or save as a PDF": "per llegir, imprimir o guardar com a PDF",
    "JSON": "JSON", "for other programs": "per a altres programes",

    # ── the shell ─────────────────────────────────────────────────────
    "Language": "Llengua",
    "Open which year?": "Quin any vols obrir?", "Export which year?": "Quin any vols exportar?", "Export {} as?": "Com vols exportar {}?",
    "Nothing written yet.": "Encara no hi ha res escrit.",
    "Nothing written for {} yet. Try: yc archive": "Encara no hi ha res escrit per a {}. Prova: yc archive",
    "{} opens on 1 December {}.": "{} s’obre l’1 de desembre de {}.",
    "yc: what's '{}'? try: yc help": "yc: què és «{}»? Prova: yc help",
    "yc: to export, say so: yc export {}": "yc: per exportar, digues-ho: yc export {}",
    "yc: {} is already there, so it's been left alone": "yc: {} ja existeix, així que no s’ha tocat",
    "yc: can't write {}: {}": "yc: no es pot escriure {}: {}",
    "YearCompass needs a terminal (or: yc export)": "YearCompass necessita un terminal (o: yc export)",
    "YearCompass can't read {} ({}).\nIt's been left alone. The last copy: {}":
        "YearCompass no pot llegir {} ({}).\nNo s’ha tocat. L’última còpia: {}",
    "YearCompass can't open {}: {}": "YearCompass no pot obrir {}: {}",
    "YearCompass couldn't save these answers, so here they are:": "YearCompass no ha pogut guardar aquestes respostes. Aquí les tens:",
}

MONTHS = ["de gener", "de febrer", "de març", "d’abril", "de maig", "de juny", "de juliol", "d’agost", "de setembre", "d’octubre",
          "de novembre", "de desembre"]

HELP = """\
YearCompass: el llibret que t’ajuda a tancar l’any i planificar el proper.

  yc             obre l’últim any
  yc 2025        obre el que tanca el 2025
  yc archive     tria un any d’una llista
  yc export      guarda un any a Baixades
  yc language    canvia la llengua
  yc welcome     torna a veure el començament
  yc where       mostra on són les teves respostes
  yc help        mostra això

  Exporta com a md, txt, html o json: yc export 2025 html
  Es guarda mentre escrius, i no surt res del teu ordinador."""
