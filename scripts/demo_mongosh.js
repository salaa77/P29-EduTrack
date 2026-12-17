(() => {
    const source = db.getSiblingDB("edutrack_db");

    function title(text) {
        print("\n========================================");
        print(text);
        print("========================================");
    }

    title("R1 - Collections");
    printjson(source.getCollectionNames());

    title("R2 - Nombre de documents");
    for (const name of source.getCollectionNames()) {
        print(name + " : " +
            source.getCollection(name).countDocuments({}));
    }

    title("R3 - Recherche individuelle");
    printjson(source.students.findOne(
        { student_id: "STU001" },
        { _id: 0 }
    ));

    title("R4 - Filtre et projection");
    printjson(source.students.find(
        { group: "G1" },
        { _id: 0, student_id: 1, first_name: 1, last_name: 1 }
    ).limit(5).toArray());

    title("R5 - Document imbrique");
    printjson(source.courses.findOne(
        { "chapters.chapter_id": "CH01" },
        { _id: 0 }
    ));

    title("R6 - Moyennes par chapitre");
    printjson(source.evaluations.aggregate([
        {
            $group: {
                _id: "$chapter_id",
                moyenne: { $avg: "$score" },
                total: { $sum: 1 }
            }
        },
        { $set: { moyenne: { $round: ["$moyenne", 2] } } },
        { $sort: { moyenne: -1 } }
    ]).toArray());

    title("R7 - Jointure et statistiques par groupe");
    printjson(source.evaluations.aggregate([
        {
            $lookup: {
                from: "students",
                localField: "student_id",
                foreignField: "student_id",
                as: "student"
            }
        },
        { $unwind: "$student" },
        {
            $group: {
                _id: "$student.group",
                moyenne: { $avg: "$score" },
                total: { $sum: 1 }
            }
        },
        { $set: { moyenne: { $round: ["$moyenne", 2] } } },
        { $sort: { moyenne: -1 } }
    ]).toArray());

    title("R8 - Extraction des chapitres");
    printjson(source.courses.aggregate([
        { $unwind: "$chapters" },
        {
            $project: {
                _id: 0,
                module: "$title",
                chapitre: "$chapters.title",
                chapter_id: "$chapters.chapter_id"
            }
        },
        { $sort: { chapter_id: 1 } }
    ]).toArray());

    title("R9 - Distribution des notes");
    printjson(source.evaluations.aggregate([
        {
            $bucket: {
                groupBy: "$score",
                boundaries: [0, 5, 10, 15, 20.01],
                default: "hors_limites",
                output: {
                    nombre: { $sum: 1 }
                }
            }
        }
    ]).toArray());

    title("R10 - Index MongoDB");
    for (const name of source.getCollectionNames()) {
        print(name);
        printjson(source.getCollection(name).getIndexes());
    }

    title("R11 - Comparaison des performances");

    const withoutIndex = source.evaluations
        .find({ score: { $lt: 10 } })
        .hint({ $natural: 1 })
        .explain("executionStats").executionStats;

    const withIndex = source.evaluations
        .find({ score: { $lt: 10 } })
        .hint("score_1")
        .explain("executionStats").executionStats;

    printjson({
        sans_index: {
            documents_examines: withoutIndex.totalDocsExamined,
            resultats: withoutIndex.nReturned
        },
        avec_index: {
            documents_examines: withIndex.totalDocsExamined,
            resultats: withIndex.nReturned
        }
    });

    title("R12 - Validation native");

    for (const name of ["students", "courses", 
                       "activities", "evaluations"]) {
        print(name);
        printjson(source.getCollectionInfos(
            { name: name }
        )[0].options);
    }

    title("R13 - CRUD dans une base temporaire");

    const demoName = "edutrack_demo_" + new ObjectId().toString();
    const demo = db.getSiblingDB(demoName);

    const options = source.getCollectionInfos(
        { name: "students" }
    )[0].options;

    try {
        demo.createCollection("students", {
            validator: options.validator,
            validationLevel: "strict",
            validationAction: "error"
        });

        demo.students.createIndex(
            { student_id: 1 },
            { unique: true }
        );

        demo.students.createIndex(
            { email: 1 },
            { unique: true }
        );

        const student = {
            student_id: "STU999",
            first_name: "Etudiant",
            last_name: "Demonstration",
            email: "demo@example.com",
            group: "G1",
            enrollment_date: new Date(),
            status: "active"
        };

        print("CREATE");
        printjson(demo.students.insertOne(student));

        print("READ");
        printjson(demo.students.findOne(
            { student_id: "STU999" }
        ));

        print("UPDATE");
        printjson(demo.students.updateOne(
            { student_id: "STU999" },
            { $set: { group: "G2" } }
        ));

        print("Test du validateur");

        try {
            demo.students.updateOne(
                { student_id: "STU999" },
                { $set: { group: "G9" } }
            );
            throw new Error("Validation non appliquee");
        } catch (error) {
            if (error.code !== 121) throw error;
            print("[OK] Document invalide refuse");
        }

        print("Test de l'index unique");

        try {
            demo.students.insertOne({
                ...student,
                email: "duplicate@example.com"
            });
            throw new Error("Index unique non applique");
        } catch (error) {
            if (error.code !== 11000) throw error;
            print("[OK] Identifiant duplique refuse");
        }

        print("DELETE");
        printjson(demo.students.deleteOne(
            { student_id: "STU999" }
        ));

        print("Documents restants : " +
            demo.students.countDocuments({}));

    } finally {
        demo.dropDatabase();
        print("[OK] Base temporaire supprimee");
    }

    title("Verification finale");
    for (const name of source.getCollectionNames()) {
        print(name + " : " +
            source.getCollection(name).countDocuments({}));
    }

    print("\nDemonstration MongoDB terminee.");
})();