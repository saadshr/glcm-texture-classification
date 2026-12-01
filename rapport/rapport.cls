% Adaptation du template ENSAM fourni ; original conservé dans template/.
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{rapport}[2026/12/01 Rapport de mini-projet ENSAM adapte]
\LoadClass[a4paper,12pt]{report}
\RequirePackage{fontspec}
\RequirePackage{polyglossia}
\setdefaultlanguage{french}
\setotherlanguage{english}
\setmainfont{Times New Roman}
\setsansfont{Arial}
\setmonofont{Consolas}[Scale=MatchLowercase]
\RequirePackage{setspace}
\onehalfspacing
\RequirePackage{amsmath}
\RequirePackage{graphicx}
\RequirePackage{float}
\RequirePackage[justification=centering]{caption}
\RequirePackage{booktabs,tabularx,longtable,array}
\RequirePackage{xcolor,listings}
\lstset{language=Python,basicstyle=\ttfamily\footnotesize,breaklines=true,columns=fullflexible,keepspaces=true,showstringspaces=false,frame=single,rulecolor=\color{black!20},captionpos=b,tabsize=4,numbers=left,numberstyle=\tiny,numbersep=7pt,aboveskip=12pt,belowskip=12pt}
\renewcommand{\lstlistingname}{Code}
\RequirePackage{titlesec,fancyhdr}
\RequirePackage[left=2.5cm,right=2.5cm,top=2cm,bottom=3.5cm]{geometry}
\RequirePackage{url}
\RequirePackage[hidelinks,unicode]{hyperref}
% Les flottants ne doivent pas interrompre une phrase du texte courant.
\AddToHook{env/table/before}{\par}
\AddToHook{env/table/after}{\par}
\urlstyle{same}
\graphicspath{{../docs/audit_final/rapport/}{../docs/screenshots/09_streamlit/}{logos/}}
\titleformat{\chapter}[display]{\normalfont\huge\bfseries}{\chaptertitlename\ \thechapter}{16pt}{\Huge}
\titlespacing*{\chapter}{0pt}{-5pt}{20pt}
\setlength{\headheight}{16pt}
\fancyhf{}
\fancyhead[L]{\small\nouppercase{\leftmark}}
\fancyfoot[L]{\scriptsize\parbox[t]{0.42\textwidth}{\nouppercase{\rightmark}}}
\fancyfoot[C]{\thepage}
\fancyfoot[R]{\small 2026--2027}
\renewcommand{\headrulewidth}{1pt}
\renewcommand{\footrulewidth}{1pt}
\renewcommand{\sectionmark}[1]{\markright{#1}}
\setcounter{tocdepth}{2}
\setcounter{secnumdepth}{2}
\setlength{\emergencystretch}{6em}
\newcommand{\code}[1]{{\small\texttt{\detokenize{#1}}}}
\newcommand{\figureaudit}[4][0.94]{%
  \par
  \begin{figure}[htbp]\centering
  \includegraphics[width=#1\linewidth,height=0.66\textheight,keepaspectratio]{#2}
  \caption{#3}\label{#4}
  \end{figure}}
