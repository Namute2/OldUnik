--
-- PostgreSQL database dump
--

-- Dumped from database version 17.2
-- Dumped by pg_dump version 17.2

-- Started on 2025-03-05 07:02:46

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- TOC entry 7 (class 2615 OID 2200)
-- Name: kindergarden; Type: SCHEMA; Schema: -; Owner: pg_database_owner
--

CREATE SCHEMA kindergarden;


ALTER SCHEMA kindergarden OWNER TO pg_database_owner;

--
-- TOC entry 4884 (class 0 OID 0)
-- Dependencies: 7
-- Name: SCHEMA kindergarden; Type: COMMENT; Schema: -; Owner: pg_database_owner
--

COMMENT ON SCHEMA kindergarden IS 'standard public schema';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 224 (class 1259 OID 16684)
-- Name: Class; Type: TABLE; Schema: kindergarden; Owner: postgres
--

CREATE TABLE kindergarden."Class" (
    "id_Занятия" integer NOT NULL,
    "Название" character varying(255) NOT NULL,
    "Дата_проведения" date,
    "Длительность" interval,
    "Время_начала" time without time zone,
    "id_Сотрудника" integer,
    "id_Группы" integer
);


ALTER TABLE kindergarden."Class" OWNER TO postgres;

--
-- TOC entry 233 (class 1259 OID 16723)
-- Name: Employee; Type: TABLE; Schema: kindergarden; Owner: postgres
--

CREATE TABLE kindergarden."Employee" (
    "id_Сотрудника" integer NOT NULL,
    "ФИО" character varying(255) NOT NULL,
    "Адрес" text,
    "Номер_телефона" character varying(20),
    "Стаж" integer,
    "id_Должности" integer
);


ALTER TABLE kindergarden."Employee" OWNER TO postgres;

--
-- TOC entry 234 (class 1259 OID 16731)
-- Name: Employee_Group; Type: TABLE; Schema: kindergarden; Owner: postgres
--

CREATE TABLE kindergarden."Employee_Group" (
    "id_Сотрудника" integer NOT NULL,
    "id_Группы" integer NOT NULL
);


ALTER TABLE kindergarden."Employee_Group" OWNER TO postgres;

--
-- TOC entry 226 (class 1259 OID 16691)
-- Name: Inventory; Type: TABLE; Schema: kindergarden; Owner: postgres
--

CREATE TABLE kindergarden."Inventory" (
    "id_Инвентаря" integer NOT NULL,
    "Номер_кровати" character varying(50),
    "Номер_шкафчика" character varying(50),
    "Количество_игрушек" integer,
    "Номер_парты" character varying(50),
    "id_Группы" integer
);


ALTER TABLE kindergarden."Inventory" OWNER TO postgres;

--
-- TOC entry 230 (class 1259 OID 16709)
-- Name: Kid; Type: TABLE; Schema: kindergarden; Owner: postgres
--

CREATE TABLE kindergarden."Kid" (
    "id_Ребёнка" integer NOT NULL,
    "ФИО" character varying(255) NOT NULL,
    "Дата_рождения" date NOT NULL,
    "Адрес" text,
    "Номер_телефона_родителя" character varying(20),
    "Стоимость_обучения" numeric(10,2),
    "id_Группы" integer
);


ALTER TABLE kindergarden."Kid" OWNER TO postgres;

--
-- TOC entry 231 (class 1259 OID 16717)
-- Name: Kid_Class; Type: TABLE; Schema: kindergarden; Owner: postgres
--

CREATE TABLE kindergarden."Kid_Class" (
    "id_Ребёнка" integer NOT NULL,
    "id_Занятия" integer NOT NULL
);


ALTER TABLE kindergarden."Kid_Class" OWNER TO postgres;

--
-- TOC entry 228 (class 1259 OID 16698)
-- Name: Medicard; Type: TABLE; Schema: kindergarden; Owner: postgres
--

CREATE TABLE kindergarden."Medicard" (
    "id_Медкарты" integer NOT NULL,
    "id_Ребёнка" integer,
    "Дата_осмотра" date,
    "Физическая_группа" character varying(50),
    "Прививки" text,
    "Заболевания" text
);


ALTER TABLE kindergarden."Medicard" OWNER TO postgres;

--
-- TOC entry 220 (class 1259 OID 16670)
-- Name: group; Type: TABLE; Schema: kindergarden; Owner: postgres
--

CREATE TABLE kindergarden."group" (
    "id_Группы" integer NOT NULL,
    "Номер" character varying(50) NOT NULL,
    "Время_тихого_часа" time without time zone,
    "Время_работы" time without time zone,
    "Время_проветривания" time without time zone
);


ALTER TABLE kindergarden."group" OWNER TO postgres;

--
-- TOC entry 222 (class 1259 OID 16677)
-- Name: job; Type: TABLE; Schema: kindergarden; Owner: postgres
--

CREATE TABLE kindergarden.job (
    "id_Должности" integer NOT NULL,
    "Название" character varying(100) NOT NULL,
    "Оклад" numeric(10,2),
    "Дата_назначения" date,
    "Рабочее_время" time without time zone
);


ALTER TABLE kindergarden.job OWNER TO postgres;

--
-- TOC entry 219 (class 1259 OID 16669)
-- Name: Группа_id_Группы_seq; Type: SEQUENCE; Schema: kindergarden; Owner: postgres
--

CREATE SEQUENCE kindergarden."Группа_id_Группы_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE kindergarden."Группа_id_Группы_seq" OWNER TO postgres;

--
-- TOC entry 4885 (class 0 OID 0)
-- Dependencies: 219
-- Name: Группа_id_Группы_seq; Type: SEQUENCE OWNED BY; Schema: kindergarden; Owner: postgres
--

ALTER SEQUENCE kindergarden."Группа_id_Группы_seq" OWNED BY kindergarden."group"."id_Группы";


--
-- TOC entry 221 (class 1259 OID 16676)
-- Name: Должность_id_Должности_seq; Type: SEQUENCE; Schema: kindergarden; Owner: postgres
--

CREATE SEQUENCE kindergarden."Должность_id_Должности_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE kindergarden."Должность_id_Должности_seq" OWNER TO postgres;

--
-- TOC entry 4886 (class 0 OID 0)
-- Dependencies: 221
-- Name: Должность_id_Должности_seq; Type: SEQUENCE OWNED BY; Schema: kindergarden; Owner: postgres
--

ALTER SEQUENCE kindergarden."Должность_id_Должности_seq" OWNED BY kindergarden.job."id_Должности";


--
-- TOC entry 223 (class 1259 OID 16683)
-- Name: Занятие_id_Занятия_seq; Type: SEQUENCE; Schema: kindergarden; Owner: postgres
--

CREATE SEQUENCE kindergarden."Занятие_id_Занятия_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE kindergarden."Занятие_id_Занятия_seq" OWNER TO postgres;

--
-- TOC entry 4887 (class 0 OID 0)
-- Dependencies: 223
-- Name: Занятие_id_Занятия_seq; Type: SEQUENCE OWNED BY; Schema: kindergarden; Owner: postgres
--

ALTER SEQUENCE kindergarden."Занятие_id_Занятия_seq" OWNED BY kindergarden."Class"."id_Занятия";


--
-- TOC entry 225 (class 1259 OID 16690)
-- Name: Инвентарь_id_Инвентаря_seq; Type: SEQUENCE; Schema: kindergarden; Owner: postgres
--

CREATE SEQUENCE kindergarden."Инвентарь_id_Инвентаря_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE kindergarden."Инвентарь_id_Инвентаря_seq" OWNER TO postgres;

--
-- TOC entry 4888 (class 0 OID 0)
-- Dependencies: 225
-- Name: Инвентарь_id_Инвентаря_seq; Type: SEQUENCE OWNED BY; Schema: kindergarden; Owner: postgres
--

ALTER SEQUENCE kindergarden."Инвентарь_id_Инвентаря_seq" OWNED BY kindergarden."Inventory"."id_Инвентаря";


--
-- TOC entry 227 (class 1259 OID 16697)
-- Name: Медкарта_id_Медкарты_seq; Type: SEQUENCE; Schema: kindergarden; Owner: postgres
--

CREATE SEQUENCE kindergarden."Медкарта_id_Медкарты_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE kindergarden."Медкарта_id_Медкарты_seq" OWNER TO postgres;

--
-- TOC entry 4889 (class 0 OID 0)
-- Dependencies: 227
-- Name: Медкарта_id_Медкарты_seq; Type: SEQUENCE OWNED BY; Schema: kindergarden; Owner: postgres
--

ALTER SEQUENCE kindergarden."Медкарта_id_Медкарты_seq" OWNED BY kindergarden."Medicard"."id_Медкарты";


--
-- TOC entry 229 (class 1259 OID 16708)
-- Name: Ребёнок_id_Ребёнка_seq; Type: SEQUENCE; Schema: kindergarden; Owner: postgres
--

CREATE SEQUENCE kindergarden."Ребёнок_id_Ребёнка_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE kindergarden."Ребёнок_id_Ребёнка_seq" OWNER TO postgres;

--
-- TOC entry 4890 (class 0 OID 0)
-- Dependencies: 229
-- Name: Ребёнок_id_Ребёнка_seq; Type: SEQUENCE OWNED BY; Schema: kindergarden; Owner: postgres
--

ALTER SEQUENCE kindergarden."Ребёнок_id_Ребёнка_seq" OWNED BY kindergarden."Kid"."id_Ребёнка";


--
-- TOC entry 232 (class 1259 OID 16722)
-- Name: Сотрудник_id_Сотрудника_seq; Type: SEQUENCE; Schema: kindergarden; Owner: postgres
--

CREATE SEQUENCE kindergarden."Сотрудник_id_Сотрудника_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE kindergarden."Сотрудник_id_Сотрудника_seq" OWNER TO postgres;

--
-- TOC entry 4891 (class 0 OID 0)
-- Dependencies: 232
-- Name: Сотрудник_id_Сотрудника_seq; Type: SEQUENCE OWNED BY; Schema: kindergarden; Owner: postgres
--

ALTER SEQUENCE kindergarden."Сотрудник_id_Сотрудника_seq" OWNED BY kindergarden."Employee"."id_Сотрудника";


--
-- TOC entry 4683 (class 2604 OID 16687)
-- Name: Class id_Занятия; Type: DEFAULT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Class" ALTER COLUMN "id_Занятия" SET DEFAULT nextval('kindergarden."Занятие_id_Занятия_seq"'::regclass);


--
-- TOC entry 4687 (class 2604 OID 16726)
-- Name: Employee id_Сотрудника; Type: DEFAULT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Employee" ALTER COLUMN "id_Сотрудника" SET DEFAULT nextval('kindergarden."Сотрудник_id_Сотрудника_seq"'::regclass);


--
-- TOC entry 4684 (class 2604 OID 16694)
-- Name: Inventory id_Инвентаря; Type: DEFAULT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Inventory" ALTER COLUMN "id_Инвентаря" SET DEFAULT nextval('kindergarden."Инвентарь_id_Инвентаря_seq"'::regclass);


--
-- TOC entry 4686 (class 2604 OID 16712)
-- Name: Kid id_Ребёнка; Type: DEFAULT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Kid" ALTER COLUMN "id_Ребёнка" SET DEFAULT nextval('kindergarden."Ребёнок_id_Ребёнка_seq"'::regclass);


--
-- TOC entry 4685 (class 2604 OID 16701)
-- Name: Medicard id_Медкарты; Type: DEFAULT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Medicard" ALTER COLUMN "id_Медкарты" SET DEFAULT nextval('kindergarden."Медкарта_id_Медкарты_seq"'::regclass);


--
-- TOC entry 4681 (class 2604 OID 16673)
-- Name: group id_Группы; Type: DEFAULT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."group" ALTER COLUMN "id_Группы" SET DEFAULT nextval('kindergarden."Группа_id_Группы_seq"'::regclass);


--
-- TOC entry 4682 (class 2604 OID 16680)
-- Name: job id_Должности; Type: DEFAULT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden.job ALTER COLUMN "id_Должности" SET DEFAULT nextval('kindergarden."Должность_id_Должности_seq"'::regclass);


--
-- TOC entry 4868 (class 0 OID 16684)
-- Dependencies: 224
-- Data for Name: Class; Type: TABLE DATA; Schema: kindergarden; Owner: postgres
--

COPY kindergarden."Class" ("id_Занятия", "Название", "Дата_проведения", "Длительность", "Время_начала", "id_Сотрудника", "id_Группы") FROM stdin;
1	Рисование	2023-01-15	01:00:00	10:00:00	1	1
2	Музыка	2023-02-20	01:30:00	11:00:00	6	2
3	Физкультура	2023-03-25	01:00:00	09:00:00	7	3
4	Лепка	2023-04-30	01:30:00	10:30:00	1	4
5	Аппликация	2023-05-05	01:00:00	11:00:00	1	5
6	Пение	2023-06-10	01:30:00	10:00:00	6	6
7	Танцы	2023-07-15	01:00:00	09:30:00	19	7
8	Чтение	2023-08-20	01:30:00	10:00:00	8	8
9	Математика	2023-09-25	01:00:00	11:00:00	1	9
10	Окружающий мир	2023-10-30	01:30:00	10:30:00	1	10
11	Английский язык	2023-11-05	01:00:00	09:00:00	20	11
12	Логопедия	2023-12-10	01:30:00	10:00:00	8	12
13	Рисование	2024-01-15	01:00:00	11:00:00	1	13
14	Музыка	2024-02-20	01:30:00	10:00:00	6	14
15	Физкультура	2024-03-25	01:00:00	09:30:00	7	15
16	Лепка	2024-04-30	01:30:00	10:30:00	1	16
17	Аппликация	2024-05-05	01:00:00	11:00:00	1	17
18	Пение	2024-06-10	01:30:00	10:00:00	6	18
19	Танцы	2024-07-15	01:00:00	09:00:00	19	19
20	Чтение	2024-08-20	01:30:00	10:30:00	8	20
21	Математика	2024-09-25	01:00:00	11:00:00	1	21
22	Окружающий мир	2024-10-30	01:30:00	10:00:00	1	22
23	Английский язык	2024-11-05	01:00:00	09:30:00	20	23
24	Логопедия	2024-12-10	01:30:00	10:00:00	8	24
25	Рисование	2025-01-15	01:00:00	11:00:00	1	25
26	Музыка	2025-02-20	01:30:00	10:00:00	6	26
27	Физкультура	2025-03-25	01:00:00	09:00:00	7	27
28	Лепка	2025-04-30	01:30:00	10:30:00	1	28
29	Аппликация	2025-05-05	01:00:00	11:00:00	1	29
30	Пение	2025-06-10	01:30:00	10:00:00	6	30
\.


--
-- TOC entry 4877 (class 0 OID 16723)
-- Dependencies: 233
-- Data for Name: Employee; Type: TABLE DATA; Schema: kindergarden; Owner: postgres
--

COPY kindergarden."Employee" ("id_Сотрудника", "ФИО", "Адрес", "Номер_телефона", "Стаж", "id_Должности") FROM stdin;
1	Иванова Мария Петровна	ул. Ленина, 1	+375291234567	5	1
2	Петров Иван Сидорович	ул. Пушкина, 5	+375297654321	3	2
3	Сидорова Анна Владимировна	пр. Мира, 10	+375331234567	10	3
4	Кузнецов Олег Николаевич	ул. Гагарина, 15	+375337654321	2	4
5	Васильева Елена Дмитриевна	ул. Садовая, 20	+375295564555	7	5
6	Николаев Сергей Иванович	ул. Лесная, 25	+375296664566	4	6
7	Алексеева Ольга Петровна	пр. Победы, 30	+375297742377	6	7
8	Федоров Дмитрий Сергеевич	ул. Центральная, 35	+37529538888	8	8
9	Морозова Татьяна Викторовна	ул. Школьная, 40	+375299931299	1	9
10	Семенов Андрей Александрович	ул. Парковая, 45	+375290320000	9	10
11	Павлова Ирина Олеговна	ул. Зеленая, 50	+375291111321	5	11
12	Козлов Владимир Михайлович	ул. Речная, 55	+375292232222	3	12
13	Лебедева Наталья Алексеевна	ул. Горная, 60	+375293332333	12	13
14	Соколов Артем Игоревич	ул. Солнечная, 65	+375294443244	2	14
15	Волкова Екатерина Павловна	ул. Луговая, 70	+375295532555	4	15
16	Андреев Павел Владимирович	ул. Полевая, 75	+375296326666	6	16
17	Григорьева Марина Сергеевна	ул. Вишневая, 80	+375297743777	3	17
18	Титов Александр Дмитриевич	ул. Кедровая, 85	+375298855888	7	18
19	Комарова Юлия Андреевна	ул. Березовая, 90	+375299996599	2	19
20	Белов Алексей Викторович	ул. Сосновая, 95	+375290021000	5	20
21	Кудрявцева Оксана Игоревна	ул. Кленовая, 100	+375293211111	4	21
22	Орлов Денис Олегович	ул. Дубовая, 105	+375292243222	8	22
23	Жукова Вероника Сергеевна	ул. Еловая, 110	+375293335433	1	23
24	Новиков Максим Андреевич	ул. Ясеневая, 115	+375294324444	3	24
25	Маркова Алина Денисовна	ул. Рябиновая, 120	+375295576555	6	25
26	Киселева Ангелина Романовна	ул. Липовая, 125	+375296326666	2	26
27	Сорокин Игорь Васильевич	ул. Вязовая, 130	+375297777677	9	27
28	Власова Дарья Андреевна	ул. Ольховая, 135	+375298843888	4	28
29	Фролов Артур Сергеевич	ул. Каштановая, 140	+375299995469	7	29
30	Давыдова Елена Игоревна	ул. Тополиная, 145	+375290120000	5	30
\.


--
-- TOC entry 4878 (class 0 OID 16731)
-- Dependencies: 234
-- Data for Name: Employee_Group; Type: TABLE DATA; Schema: kindergarden; Owner: postgres
--

COPY kindergarden."Employee_Group" ("id_Сотрудника", "id_Группы") FROM stdin;
1	1
2	1
3	2
4	2
5	3
6	3
7	4
8	4
9	5
10	5
11	6
12	6
13	7
14	7
15	8
16	8
17	9
18	9
19	10
20	10
21	11
22	11
23	12
24	12
25	13
26	13
27	14
28	14
29	15
30	15
\.


--
-- TOC entry 4870 (class 0 OID 16691)
-- Dependencies: 226
-- Data for Name: Inventory; Type: TABLE DATA; Schema: kindergarden; Owner: postgres
--

COPY kindergarden."Inventory" ("id_Инвентаря", "Номер_кровати", "Номер_шкафчика", "Количество_игрушек", "Номер_парты", "id_Группы") FROM stdin;
1	Кровать-1	Шкаф-1	20	Парта-1	1
2	Кровать-2	Шкаф-2	15	Парта-2	1
3	Кровать-3	Шкаф-3	25	Парта-3	2
4	Кровать-4	Шкаф-4	18	Парта-4	2
5	Кровать-5	Шкаф-5	22	Парта-5	3
6	Кровать-6	Шкаф-6	17	Парта-6	3
7	Кровать-7	Шкаф-7	19	Парта-7	4
8	Кровать-8	Шкаф-8	21	Парта-8	4
9	Кровать-9	Шкаф-9	23	Парта-9	5
10	Кровать-10	Шкаф-10	16	Парта-10	5
11	Кровать-11	Шкаф-11	24	Парта-11	6
12	Кровать-12	Шкаф-12	14	Парта-12	6
13	Кровать-13	Шкаф-13	20	Парта-13	7
14	Кровать-14	Шкаф-14	18	Парта-14	7
15	Кровать-15	Шкаф-15	22	Парта-15	8
16	Кровать-16	Шкаф-16	19	Парта-16	8
17	Кровать-17	Шкаф-17	21	Парта-17	9
18	Кровать-18	Шкаф-18	17	Парта-18	9
19	Кровать-19	Шкаф-19	23	Парта-19	10
20	Кровать-20	Шкаф-20	15	Парта-20	10
21	Кровать-21	Шкаф-21	20	Парта-21	11
22	Кровать-22	Шкаф-22	16	Парта-22	11
23	Кровать-23	Шкаф-23	24	Парта-23	12
24	Кровать-24	Шкаф-24	18	Парта-24	12
25	Кровать-25	Шкаф-25	19	Парта-25	13
26	Кровать-26	Шкаф-26	21	Парта-26	13
27	Кровать-27	Шкаф-27	22	Парта-27	14
28	Кровать-28	Шкаф-28	17	Парта-28	14
29	Кровать-29	Шкаф-29	23	Парта-29	15
30	Кровать-30	Шкаф-30	15	Парта-30	15
\.


--
-- TOC entry 4874 (class 0 OID 16709)
-- Dependencies: 230
-- Data for Name: Kid; Type: TABLE DATA; Schema: kindergarden; Owner: postgres
--

COPY kindergarden."Kid" ("id_Ребёнка", "ФИО", "Дата_рождения", "Адрес", "Номер_телефона_родителя", "Стоимость_обучения", "id_Группы") FROM stdin;
1	Сидоров Алексей Иванович	2019-03-15	ул. Зеленая, 10	+375291234567	15000.00	1
2	Петрова Анна Сергеевна	2020-07-20	ул. Красная, 5	+375297654321	12000.00	2
3	Иванов Максим Олегович	2018-05-10	пр. Солнечный, 3	+375331234567	17000.00	3
4	Смирнова Елизавета Дмитриевна	2017-12-01	ул. Лесная, 7	+375337654321	20000.00	4
5	Козлов Денис Андреевич	2019-11-25	ул. Садовая, 12	+375291122334	13000.00	5
6	Васильева София Алексеевна	2020-02-14	пр. Цветочный, 9	+375294455667	11000.00	6
7	Николаев Артем Игоревич	2018-08-30	ул. Парковая, 15	+375297788990	16000.00	7
8	Морозова Виктория Сергеевна	2017-06-05	ул. Речная, 20	+375290010001	18000.00	8
9	Федоров Кирилл Павлович	2019-04-18	пр. Горный, 25	+375293344556	14000.00	9
10	Алексеева Марина Владимировна	2020-09-12	ул. Сосновая, 30	+375296677889	12500.00	10
11	Павлов Даниил Андреевич	2018-01-22	ул. Березовая, 35	+375299900001	15500.00	11
12	Семенова Ксения Игоревна	2017-03-08	пр. Полевой, 40	+375291231231	19000.00	12
13	Волков Егор Денисович	2019-10-05	ул. Вишневая, 45	+375294564567	13500.00	13
14	Андреева Алина Петровна	2020-12-19	ул. Ягодная, 50	+375297897890	11500.00	14
15	Киселев Михаил Сергеевич	2018-07-07	пр. Фруктовый, 55	+375291112223	16500.00	15
16	Маркова Арина Денисовна	2019-09-25	ул. Ореховая, 60	+375294445556	14500.00	16
17	Соколова Вероника Андреевна	2020-03-12	ул. Сливовая, 65	+375297778889	12500.00	17
18	Титов Илья Владимирович	2017-11-18	пр. Яблочный, 70	+375290001112	17500.00	18
19	Кудрявцева Екатерина Сергеевна	2018-04-30	ул. Грушевая, 75	+375293334445	15500.00	19
20	Орлов Дмитрий Олегович	2019-12-05	ул. Абрикосовая, 80	+375296667778	13500.00	20
21	Жукова Анна Игоревна	2020-05-20	пр. Вишневый, 85	+375299998887	11500.00	21
22	Новиков Арсений Дмитриевич	2017-08-15	ул. Смородиновая, 90	+375292221113	19500.00	22
23	Власов Данила Андреевич	2018-02-10	ул. Малиновая, 95	+375295554446	14500.00	23
24	Фролова Полина Сергеевна	2019-06-25	пр. Клубничный, 100	+375298887779	12500.00	24
25	Давыдов Артем Игоревич	2020-01-30	ул. Черничная, 105	+375291119998	16500.00	25
26	Комаров Владислав Денисович	2017-09-12	ул. Клюквенная, 110	+375294442223	15500.00	26
27	Белова Анастасия Олеговна	2018-03-18	пр. Брусничный, 115	+375297775556	13500.00	27
28	Сорокин Никита Владимирович	2019-10-22	ул. Рябиновая, 120	+375290008887	11500.00	28
29	Григорьева Виктория Андреевна	2020-04-05	ул. Калиновая, 125	+375293331112	18500.00	29
30	Лебедев Денис Сергеевич	2017-07-28	пр. Смородиновый, 130	+375296664445	14500.00	30
\.


--
-- TOC entry 4875 (class 0 OID 16717)
-- Dependencies: 231
-- Data for Name: Kid_Class; Type: TABLE DATA; Schema: kindergarden; Owner: postgres
--

COPY kindergarden."Kid_Class" ("id_Ребёнка", "id_Занятия") FROM stdin;
1	1
2	2
3	3
4	4
5	5
6	6
7	7
8	8
9	9
10	10
11	11
12	12
13	13
14	14
15	15
16	16
17	17
18	18
19	19
20	20
21	21
22	22
23	23
24	24
25	25
26	26
27	27
28	28
29	29
30	30
\.


--
-- TOC entry 4872 (class 0 OID 16698)
-- Dependencies: 228
-- Data for Name: Medicard; Type: TABLE DATA; Schema: kindergarden; Owner: postgres
--

COPY kindergarden."Medicard" ("id_Медкарты", "id_Ребёнка", "Дата_осмотра", "Физическая_группа", "Прививки", "Заболевания") FROM stdin;
1	1	2023-01-10	Основная	Все прививки сделаны	Нет заболеваний
2	2	2023-02-15	Подготовительная	Все прививки сделаны	Аллергия на пыль
3	3	2023-03-20	Основная	Отсутствует прививка от гриппа	Нет заболеваний
4	4	2023-04-25	Специальная	Все прививки сделаны	Астма
5	5	2023-05-30	Основная	Все прививки сделаны	Нет заболеваний
6	6	2023-06-05	Подготовительная	Отсутствует прививка от кори	Нет заболеваний
7	7	2023-07-10	Основная	Все прививки сделаны	Аллергия на шерсть
8	8	2023-08-15	Специальная	Все прививки сделаны	Нет заболеваний
9	9	2023-09-20	Основная	Отсутствует прививка от ветрянки	Нет заболеваний
10	10	2023-10-25	Подготовительная	Все прививки сделаны	Аллергия на пыльцу
11	11	2023-11-30	Основная	Все прививки сделаны	Нет заболеваний
12	12	2023-12-05	Специальная	Отсутствует прививка от гепатита	Нет заболеваний
13	13	2024-01-10	Основная	Все прививки сделаны	Аллергия на молоко
14	14	2024-02-15	Подготовительная	Все прививки сделаны	Нет заболеваний
15	15	2024-03-20	Основная	Отсутствует прививка от краснухи	Нет заболеваний
16	16	2024-04-25	Специальная	Все прививки сделаны	Аллергия на орехи
17	17	2024-05-30	Основная	Все прививки сделаны	Нет заболеваний
18	18	2024-06-05	Подготовительная	Отсутствует прививка от паротита	Нет заболеваний
19	19	2024-07-10	Основная	Все прививки сделаны	Аллергия на пыль
20	20	2024-08-15	Специальная	Все прививки сделаны	Нет заболеваний
21	21	2024-09-20	Основная	Отсутствует прививка от гриппа	Нет заболеваний
22	22	2024-10-25	Подготовительная	Все прививки сделаны	Астма
23	23	2024-11-30	Основная	Все прививки сделаны	Нет заболеваний
24	24	2024-12-05	Специальная	Отсутствует прививка от кори	Нет заболеваний
25	25	2025-01-10	Основная	Все прививки сделаны	Аллергия на шерсть
26	26	2025-02-15	Подготовительная	Все прививки сделаны	Нет заболеваний
27	27	2025-03-20	Основная	Отсутствует прививка от ветрянки	Нет заболеваний
28	28	2025-04-25	Специальная	Все прививки сделаны	Аллергия на пыльцу
29	29	2025-05-30	Основная	Все прививки сделаны	Нет заболеваний
30	30	2025-06-05	Подготовительная	Отсутствует прививка от гепатита	Нет заболеваний
\.


--
-- TOC entry 4864 (class 0 OID 16670)
-- Dependencies: 220
-- Data for Name: group; Type: TABLE DATA; Schema: kindergarden; Owner: postgres
--

COPY kindergarden."group" ("id_Группы", "Номер", "Время_тихого_часа", "Время_работы", "Время_проветривания") FROM stdin;
1	Ясли-1	13:00:00	08:00:00	10:00:00
2	Младшая-2	13:30:00	08:30:00	10:30:00
3	Средняя-3	14:00:00	09:00:00	11:00:00
4	Старшая-4	14:30:00	09:30:00	11:30:00
5	Подготовительная-5	15:00:00	10:00:00	12:00:00
6	Ясли-6	13:15:00	08:15:00	10:15:00
7	Младшая-7	13:45:00	08:45:00	10:45:00
8	Средняя-8	14:15:00	09:15:00	11:15:00
9	Старшая-9	14:45:00	09:45:00	11:45:00
10	Подготовительная-10	15:15:00	10:15:00	12:15:00
11	Ясли-11	13:05:00	08:05:00	10:05:00
12	Младшая-12	13:35:00	08:35:00	10:35:00
13	Средняя-13	14:05:00	09:05:00	11:05:00
14	Старшая-14	14:35:00	09:35:00	11:35:00
15	Подготовительная-15	15:05:00	10:05:00	12:05:00
16	Ясли-16	13:10:00	08:10:00	10:10:00
17	Младшая-17	13:40:00	08:40:00	10:40:00
18	Средняя-18	14:10:00	09:10:00	11:10:00
19	Старшая-19	14:40:00	09:40:00	11:40:00
20	Подготовительная-20	15:10:00	10:10:00	12:10:00
21	Ясли-21	13:20:00	08:20:00	10:20:00
22	Младшая-22	13:50:00	08:50:00	10:50:00
23	Средняя-23	14:20:00	09:20:00	11:20:00
24	Старшая-24	14:50:00	09:50:00	11:50:00
25	Подготовительная-25	15:20:00	10:20:00	12:20:00
26	Ясли-26	13:25:00	08:25:00	10:25:00
27	Младшая-27	13:55:00	08:55:00	10:55:00
28	Средняя-28	14:25:00	09:25:00	11:25:00
29	Старшая-29	14:55:00	09:55:00	11:55:00
30	Подготовительная-30	15:25:00	10:25:00	12:25:00
\.


--
-- TOC entry 4866 (class 0 OID 16677)
-- Dependencies: 222
-- Data for Name: job; Type: TABLE DATA; Schema: kindergarden; Owner: postgres
--

COPY kindergarden.job ("id_Должности", "Название", "Оклад", "Дата_назначения", "Рабочее_время") FROM stdin;
1	Воспитатель	1200.00	2020-05-01	08:00:00
2	Нянечка	900.00	2021-02-15	07:30:00
3	Заведующий	2500.00	2019-10-10	09:00:00
4	Повар	1000.00	2022-03-01	06:00:00
5	Медсестра	1300.00	2021-07-20	08:30:00
6	Музыкальный руководитель	1200.00	2020-09-01	10:00:00
7	Инструктор по физкультуре	1100.00	2022-01-15	09:00:00
8	Логопед	1500.00	2018-11-05	08:00:00
9	Психолог	1400.00	2019-04-12	08:30:00
10	Охранник	950.00	2023-01-10	20:00:00
11	Бухгалтер	1600.00	2017-06-01	09:00:00
12	Уборщица	850.00	2022-05-20	07:00:00
13	Старший воспитатель	1800.00	2016-08-15	08:00:00
14	Младший воспитатель	900.00	2023-03-01	08:00:00
15	Заместитель заведующего	2000.00	2018-09-01	09:00:00
16	Шеф-повар	1200.00	2021-04-01	06:30:00
17	Помощник повара	800.00	2022-07-10	07:00:00
18	Медбрат	1250.00	2020-11-20	08:00:00
19	Хореограф	1100.00	2021-09-15	10:00:00
20	Арт-терапевт	1300.00	2022-02-01	09:30:00
21	Секретарь	950.00	2023-05-01	08:30:00
22	Кадровик	1400.00	2019-07-01	09:00:00
23	Электрик	1000.00	2020-01-15	08:00:00
24	Сантехник	950.00	2021-03-10	08:00:00
25	Водитель	900.00	2022-04-20	07:00:00
26	Садовник	850.00	2023-02-01	06:00:00
27	Библиотекарь	950.00	2018-05-15	09:00:00
28	Программист	2000.00	2017-10-01	10:00:00
29	Маркетолог	1600.00	2019-12-01	09:00:00
30	Юрист	1800.00	2020-08-10	08:30:00
\.


--
-- TOC entry 4892 (class 0 OID 0)
-- Dependencies: 219
-- Name: Группа_id_Группы_seq; Type: SEQUENCE SET; Schema: kindergarden; Owner: postgres
--

SELECT pg_catalog.setval('kindergarden."Группа_id_Группы_seq"', 30, true);


--
-- TOC entry 4893 (class 0 OID 0)
-- Dependencies: 221
-- Name: Должность_id_Должности_seq; Type: SEQUENCE SET; Schema: kindergarden; Owner: postgres
--

SELECT pg_catalog.setval('kindergarden."Должность_id_Должности_seq"', 30, true);


--
-- TOC entry 4894 (class 0 OID 0)
-- Dependencies: 223
-- Name: Занятие_id_Занятия_seq; Type: SEQUENCE SET; Schema: kindergarden; Owner: postgres
--

SELECT pg_catalog.setval('kindergarden."Занятие_id_Занятия_seq"', 60, true);


--
-- TOC entry 4895 (class 0 OID 0)
-- Dependencies: 225
-- Name: Инвентарь_id_Инвентаря_seq; Type: SEQUENCE SET; Schema: kindergarden; Owner: postgres
--

SELECT pg_catalog.setval('kindergarden."Инвентарь_id_Инвентаря_seq"', 30, true);


--
-- TOC entry 4896 (class 0 OID 0)
-- Dependencies: 227
-- Name: Медкарта_id_Медкарты_seq; Type: SEQUENCE SET; Schema: kindergarden; Owner: postgres
--

SELECT pg_catalog.setval('kindergarden."Медкарта_id_Медкарты_seq"', 30, true);


--
-- TOC entry 4897 (class 0 OID 0)
-- Dependencies: 229
-- Name: Ребёнок_id_Ребёнка_seq; Type: SEQUENCE SET; Schema: kindergarden; Owner: postgres
--

SELECT pg_catalog.setval('kindergarden."Ребёнок_id_Ребёнка_seq"', 30, true);


--
-- TOC entry 4898 (class 0 OID 0)
-- Dependencies: 232
-- Name: Сотрудник_id_Сотрудника_seq; Type: SEQUENCE SET; Schema: kindergarden; Owner: postgres
--

SELECT pg_catalog.setval('kindergarden."Сотрудник_id_Сотрудника_seq"', 30, true);


--
-- TOC entry 4689 (class 2606 OID 16675)
-- Name: group Группа_pkey; Type: CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."group"
    ADD CONSTRAINT "Группа_pkey" PRIMARY KEY ("id_Группы");


--
-- TOC entry 4691 (class 2606 OID 16682)
-- Name: job Должность_pkey; Type: CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden.job
    ADD CONSTRAINT "Должность_pkey" PRIMARY KEY ("id_Должности");


--
-- TOC entry 4693 (class 2606 OID 16689)
-- Name: Class Занятие_pkey; Type: CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Class"
    ADD CONSTRAINT "Занятие_pkey" PRIMARY KEY ("id_Занятия");


--
-- TOC entry 4695 (class 2606 OID 16696)
-- Name: Inventory Инвентарь_pkey; Type: CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Inventory"
    ADD CONSTRAINT "Инвентарь_pkey" PRIMARY KEY ("id_Инвентаря");


--
-- TOC entry 4697 (class 2606 OID 16707)
-- Name: Medicard Медкарта_id_Ребёнка_key; Type: CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Medicard"
    ADD CONSTRAINT "Медкарта_id_Ребёнка_key" UNIQUE ("id_Ребёнка");


--
-- TOC entry 4699 (class 2606 OID 16705)
-- Name: Medicard Медкарта_pkey; Type: CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Medicard"
    ADD CONSTRAINT "Медкарта_pkey" PRIMARY KEY ("id_Медкарты");


--
-- TOC entry 4701 (class 2606 OID 16716)
-- Name: Kid Ребёнок_pkey; Type: CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Kid"
    ADD CONSTRAINT "Ребёнок_pkey" PRIMARY KEY ("id_Ребёнка");


--
-- TOC entry 4703 (class 2606 OID 16721)
-- Name: Kid_Class Ребёнок_Занятие_pkey; Type: CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Kid_Class"
    ADD CONSTRAINT "Ребёнок_Занятие_pkey" PRIMARY KEY ("id_Ребёнка", "id_Занятия");


--
-- TOC entry 4705 (class 2606 OID 16730)
-- Name: Employee Сотрудник_pkey; Type: CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Employee"
    ADD CONSTRAINT "Сотрудник_pkey" PRIMARY KEY ("id_Сотрудника");


--
-- TOC entry 4707 (class 2606 OID 16735)
-- Name: Employee_Group Сотрудник_Группа_pkey; Type: CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Employee_Group"
    ADD CONSTRAINT "Сотрудник_Группа_pkey" PRIMARY KEY ("id_Сотрудника", "id_Группы");


--
-- TOC entry 4708 (class 2606 OID 16736)
-- Name: Class fk_Занятие_Группа; Type: FK CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Class"
    ADD CONSTRAINT "fk_Занятие_Группа" FOREIGN KEY ("id_Группы") REFERENCES kindergarden."group"("id_Группы");


--
-- TOC entry 4709 (class 2606 OID 16741)
-- Name: Class fk_Занятие_Сотрудник; Type: FK CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Class"
    ADD CONSTRAINT "fk_Занятие_Сотрудник" FOREIGN KEY ("id_Сотрудника") REFERENCES kindergarden."Employee"("id_Сотрудника");


--
-- TOC entry 4710 (class 2606 OID 16746)
-- Name: Inventory fk_Инвентарь_Группа; Type: FK CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Inventory"
    ADD CONSTRAINT "fk_Инвентарь_Группа" FOREIGN KEY ("id_Группы") REFERENCES kindergarden."group"("id_Группы");


--
-- TOC entry 4711 (class 2606 OID 16751)
-- Name: Medicard fk_Медкарта_Ребёнок; Type: FK CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Medicard"
    ADD CONSTRAINT "fk_Медкарта_Ребёнок" FOREIGN KEY ("id_Ребёнка") REFERENCES kindergarden."Kid"("id_Ребёнка");


--
-- TOC entry 4712 (class 2606 OID 16756)
-- Name: Kid fk_Ребёнок_Группа; Type: FK CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Kid"
    ADD CONSTRAINT "fk_Ребёнок_Группа" FOREIGN KEY ("id_Группы") REFERENCES kindergarden."group"("id_Группы");


--
-- TOC entry 4713 (class 2606 OID 16761)
-- Name: Kid_Class fk_Ребёнок_Занятие_Занятие; Type: FK CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Kid_Class"
    ADD CONSTRAINT "fk_Ребёнок_Занятие_Занятие" FOREIGN KEY ("id_Занятия") REFERENCES kindergarden."Class"("id_Занятия");


--
-- TOC entry 4714 (class 2606 OID 16766)
-- Name: Kid_Class fk_Ребёнок_Занятие_Ребёнок; Type: FK CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Kid_Class"
    ADD CONSTRAINT "fk_Ребёнок_Занятие_Ребёнок" FOREIGN KEY ("id_Ребёнка") REFERENCES kindergarden."Kid"("id_Ребёнка");


--
-- TOC entry 4716 (class 2606 OID 16776)
-- Name: Employee_Group fk_Сотрудник_Группа_Группа; Type: FK CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Employee_Group"
    ADD CONSTRAINT "fk_Сотрудник_Группа_Группа" FOREIGN KEY ("id_Группы") REFERENCES kindergarden."group"("id_Группы");


--
-- TOC entry 4717 (class 2606 OID 16781)
-- Name: Employee_Group fk_Сотрудник_Группа_Сотрудник; Type: FK CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Employee_Group"
    ADD CONSTRAINT "fk_Сотрудник_Группа_Сотрудник" FOREIGN KEY ("id_Сотрудника") REFERENCES kindergarden."Employee"("id_Сотрудника");


--
-- TOC entry 4715 (class 2606 OID 16771)
-- Name: Employee fk_Сотрудник_Должность; Type: FK CONSTRAINT; Schema: kindergarden; Owner: postgres
--

ALTER TABLE ONLY kindergarden."Employee"
    ADD CONSTRAINT "fk_Сотрудник_Должность" FOREIGN KEY ("id_Должности") REFERENCES kindergarden.job("id_Должности");


-- Completed on 2025-03-05 07:02:46

--
-- PostgreSQL database dump complete
--

