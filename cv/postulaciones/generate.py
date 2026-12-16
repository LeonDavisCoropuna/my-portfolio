"""Generate tailored CVs without overwriting the Harvard master."""
import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "messages/es.json").read_text())
MASTER = (ROOT / "cv/CV___Harvard_like/main.tex").read_text()
PREAMBLE = MASTER.split(r"\begin{document}")[0]
HEADER = MASTER.split(r"\begin{center}", 1)[1].split(r"\end{center}", 1)[0]
OLD_TAGLINE = r"Desarrollador backend \textbullet\ Java/Spring Boot \textbullet\ IA aplicada"


def esc(text):
    replacements = {
        "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
        "→": r"$\rightarrow$", "≤": r"$\leq$", "₂": r"$_2$",
        "—": "---", "–": "--", "·": r"\textbullet{}",
    }
    return "".join(replacements.get(c, c) for c in str(text))


def bold(text):
    return r"\textbf{" + esc(text) + "}"


def section(text):
    return r"\cvsection{" + esc(text) + "}"


def link(url, label):
    return r"\href{" + url.replace("#", r"\#") + "}{" + esc(label) + "}"


def bullets(items):
    return "\n".join([r"\begin{itemize}"] +
                     [r"\item " + esc(x) for x in items] + [r"\end{itemize}"])


def experience(order):
    exp = DATA["ExperienceData"][0]
    clients = {x["client"]: x for x in exp["engagements"]}
    parts = [
        section("Experiencia profesional"),
        bold(exp["company"]) + r" \hfill " + esc(exp["location"]) + r"\\"
        + bold(exp["role"]) + r" \hfill " + esc(exp["period"]),
        "Desarrollo backend como consultor asignado a clientes del sector financiero.",
    ]
    for name in order:
        eng = clients[name]
        parts += [
            r"\client{" + esc(name) + " --- " + esc(eng["role"]) + "}",
            esc(eng["period"]),
            bullets(eng["bullets"]),
        ]
    return "\n\n".join(parts)


PROJECT_BULLETS = {
    "enrollment-management": [
        "Implementé un microservicio de gestión de cursos con C# y .NET, "
        "organizado mediante DDD en capas Application, Domain, Infrastructure y Web.API.",
        "Desarrollé operaciones CRUD, integración con SQL Server y exposición de API REST.",
        "Realicé pruebas de API con Postman y Swagger, de rendimiento con Apache JMeter "
        "y de seguridad con OWASP ZAP.",
    ],
    "chat-real-time": [
        "Construí una aplicación de mensajería en tiempo real con MongoDB, Express, "
        "React, Node.js y TypeScript para tipado de extremo a extremo.",
        "Configuré Docker Compose para desarrollo y producción, Nginx como proxy inverso "
        "y despliegue en AWS EC2.",
    ],
    "clone-classroom": [
        "Implementé autenticación con Google OAuth, sesiones persistentes y almacenamiento "
        "de materiales en Google Drive.",
        "Modelé datos con Prisma sobre MySQL y organicé el sistema con arquitectura MVC "
        "en TypeScript y Node.js.",
    ],
}


def projects(keys):
    parts = [section("Proyectos personales y académicos"),
             "Experiencia de proyectos; no corresponde a puestos laborales en .NET o Node.js."]
    for key in keys:
        p = DATA["ProjectsData"][key]
        parts += [
            r"\client{" + esc(p["title"]) + "}",
            esc(p["role"]) + r" \hfill " + esc(p["period"]) + r"\\"
            + link(p["links"]["github"], "Repositorio"),
            bullets(PROJECT_BULLETS[key]),
        ]
    return "\n\n".join(parts)


def skills(lines):
    return "\n\n".join([section("Competencias relevantes")] +
                       [bold(k + ":") + " " + esc(v) for k, v in lines])


def education():
    ed = DATA["EducationData"][0]
    return "\n\n".join([
        section("Educación"),
        bold(ed["institution"]) + r" \hfill " + esc(ed["location"]) + r"\\"
        + esc(ed["degree"]) + r" \hfill " + esc(ed["period"]),
        "Seleccionado para asistir al CLEI 2024 (Argentina) y SBSeg 2025 (Brasil).",
    ])


def research():
    pubs = DATA["PublicationsData"]
    return "\n\n".join([
        section("Publicaciones"),
        "Autor principal de ambas publicaciones:",
        bullets([
            "X-ITFormer: Balanced Fusion and Multilevel Auditing for Multimodal Time-Series QA. "
            "Research Article, IJACSA, vol. 17, n.º 10 (2026).",
        ]),
        link(pubs["xitformer"]["links"]["doi"], "DOI: " + pubs["xitformer"]["doi"]),
        bullets([
            "CRIMQA: A Natural Language Question Answering System for Exploring Urban Crime "
            "Perceptions and Patterns through Interactive Maps. Conference paper, SCCC 2025; "
            "publicado en IEEE Xplore.",
        ]),
        link(pubs["crimqa"]["links"]["doi"], "DOI: " + pubs["crimqa"]["doi"]),
    ])


def certs():
    parts = [section("Certificaciones"), r"\begin{itemize}"]
    for c in DATA["CertificationsData"]:
        parts.append(r"\item " + link(c["url"], c["name"]) + " --- " + esc(c["issuer"]) + ".")
    return "\n".join(parts + [r"\end{itemize}"])


CONFIGS = [
    {
        "file": "CV_Leon_Davis_Orbita_FullStack",
        "tagline": r"Desarrollador Full-Stack \textbullet\ TypeScript/Node.js \textbullet\ Redis y AWS",
        "profile": "Bachiller en Ciencia de la Computación, residente en Arequipa, Perú. "
        "Desarrollo proyectos full-stack con TypeScript, Node.js, Express y React, con "
        "autenticación, persistencia y despliegue en AWS. Mi experiencia profesional "
        "en ArqSoft comprende servicios backend para clientes financieros, PostgreSQL "
        "y AWS en Niubiz, además de Redis y mensajería asíncrona en Nuam. "
        "Aporto experiencia transferible en desarrollo de "
        "interfaces y APIs, integración de sistemas y procesamiento de datos.",
        "order": ["Scotiabank Perú", "Cavali", "Nuam", "Niubiz"],
        "projects": ["chat-real-time", "clone-classroom"],
        "projects_first": True,
        "projects_intro": "Aplicaciones full-stack con TypeScript y Node.js; "
        "experiencia de proyectos diferenciada de las asignaciones profesionales en ArqSoft.",
        "skills": [
            ("Full-stack", "TypeScript, JavaScript, Node.js, Express, React, Next.js y Tailwind CSS."),
            ("Datos", "PostgreSQL en Niubiz; SQL Server y DB2 en ArqSoft; "
             "MySQL/Prisma en Classroom y MongoDB en Chat."),
            ("Asincronía", "Redis, Kafka, JMS y ActiveMQ Artemis en experiencia profesional."),
            ("Cloud y entrega", "AWS CloudWatch, EKS, S3 y EventBridge en Niubiz; "
             "EC2, Docker Compose y Nginx en Chat; Postman/Swagger en proyectos."),
            ("IA para desarrollo", "Uso de OpenCode en la evolución del portafolio y generación de CVs, "
             "con revisión de cambios y comprobaciones de TypeScript, ESLint y build."),
        ],
    },
    {
        "file": "CV_Leon_Davis_KPaz_Java_Pagos",
        "tagline": r"Desarrollador backend \textbullet\ Java/Spring Boot \textbullet\ Integraciones financieras",
        "profile": "Bachiller en Ciencia de la Computación con experiencia profesional "
        "en desarrollo backend para clientes del sector financiero mediante ArqSoft. "
        "Trabajo con Java/Spring Boot, arquitectura hexagonal, DDD, migraciones de datos, "
        "SQL Server y DB2. Experiencia en integraciones corporativas y mensajería asíncrona; "
        "desarrollo de APIs REST y pruebas de API en proyectos personales y académicos.",
        "order": ["Scotiabank Perú", "Cavali", "Nuam"],
        "projects": ["enrollment-management", "chat-real-time"],
        "skills": [
            ("Backend e integración", "Java 8/11/14/25, Spring Boot, arquitectura hexagonal, "
             "DDD, IBM App Connect, JavaScript y SQL/ESQL."),
            ("Datos y mensajería", "SQL Server, IBM DB2, AS/400, ETL, Kafka, Redis, JMS y ActiveMQ Artemis."),
            ("Práctica en proyectos", "API REST, .NET/C#, Postman, Swagger, Apache JMeter y OWASP ZAP."),
            ("Despliegue", "Linux, SSH, Docker, Nginx y AWS EC2."),
        ],
    },
    {
        "file": "CV_Leon_Davis_Inetum_NET_Junior",
        "tagline": r"Backend \textbullet\ Proyectos con .NET/C\# \textbullet\ Java e integraciones",
        "profile": "Bachiller en Ciencia de la Computación con desarrollo de proyectos en C# y .NET "
        "para APIs REST, persistencia en SQL Server y arquitectura DDD en capas. "
        "Experiencia laboral como Analista Programador en ArqSoft, realizando desarrollo "
        "backend Java/Spring Boot e integraciones con IBM App Connect, SQL y ESQL para clientes "
        "financieros. La experiencia con .NET corresponde a proyectos, no a un puesto laboral.",
        "order": ["Scotiabank Perú", "Cavali", "Nuam"],
        "projects": ["enrollment-management", "clone-classroom"],
        "skills": [
            ("Proyectos .NET", "C#, .NET, DDD en capas, API REST, CRUD y SQL Server."),
            ("Pruebas en proyectos", "Postman, Swagger, Apache JMeter y OWASP ZAP."),
            ("Experiencia profesional", "Java, Spring Boot, SQL Server, DB2, IBM App Connect, "
             "SQL/ESQL e integración entre sistemas."),
            ("Otras herramientas", "JavaScript, TypeScript, MySQL, Prisma, Docker y Linux."),
        ],
        "projects_first": True,
    },
    {
        "file": "CV_Leon_Davis_NTTData_Java_Microservicios",
        "tagline": r"Desarrollador backend \textbullet\ Java/Spring Boot \textbullet\ Microservicios",
        "profile": "Bachiller en Ciencia de la Computación con experiencia profesional en microservicios "
        "Java/Spring Boot, arquitectura hexagonal y DDD para clientes financieros. "
        "Trabajo con SQL Server, DB2, Redis e integraciones asíncronas mediante Kafka, "
        "JMS y ActiveMQ Artemis. Complemento la experiencia laboral con proyectos de APIs REST "
        "y persistencia relacional y no relacional.",
        "order": ["Scotiabank Perú", "Nuam", "Cavali"],
        "projects": ["enrollment-management", "chat-real-time"],
        "skills": [
            ("Backend", "Java 8/11/14/25, Spring Boot, microservicios, arquitectura hexagonal y DDD."),
            ("Datos", "SQL Server y DB2 en experiencia profesional; Redis; MongoDB en proyecto personal."),
            ("Integración", "Apache Kafka, ActiveMQ Artemis, JMS, IBM App Connect y SQL/ESQL."),
            ("Proyectos y despliegue", "API REST, Postman, Swagger, Docker, Linux, Nginx y AWS EC2."),
        ],
    },
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", help="Generate only the configuration with this exact file stem.")
    args = parser.parse_args()
    configs = [cfg for cfg in CONFIGS if not args.only or cfg["file"] == args.only]
    if not configs:
        parser.error("Unknown CV file stem.")
    build = Path("/tmp/opencode/cv-postulaciones-build")
    build.mkdir(parents=True, exist_ok=True)
    for cfg in configs:
        header = HEADER.replace(OLD_TAGLINE, cfg["tagline"])
        first = projects(cfg["projects"]) if cfg.get("projects_first") else experience(cfg["order"])
        if cfg.get("projects_intro"):
            first = first.replace(
                "Experiencia de proyectos; no corresponde a puestos laborales en .NET o Node.js.",
                esc(cfg["projects_intro"]),
            )
        second = experience(cfg["order"]) if cfg.get("projects_first") else projects(cfg["projects"])
        content = [
            PREAMBLE, r"\begin{document}", r"\begin{center}" + header + r"\end{center}",
            section("Perfil profesional"), esc(cfg["profile"]),
            first, skills(cfg["skills"]), r"\newpage",
            second, education(), certs(), research(), r"\end{document}",
        ]
        tex = OUT / (cfg["file"] + ".tex")
        tex.write_text("\n\n".join(content) + "\n")
        result = subprocess.run(
            ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error",
             f"-outdir={build}", tex.name],
            cwd=OUT, text=True, capture_output=True,
        )
        (build / (cfg["file"] + ".build.log")).write_text(result.stdout + result.stderr)
        result.check_returncode()
        log = (build / (cfg["file"] + ".log")).read_text()
        if re.search(r"Overfull \\[hv]box", log):
            raise RuntimeError(f"Overflow: {tex.name}")
        pdf = OUT / (cfg["file"] + ".pdf")
        shutil.copyfile(build / pdf.name, pdf)
        print(pdf)


if __name__ == "__main__":
    main()
