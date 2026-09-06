class StudentProfile {
  final double hscPercentage;
  final String stream;
  final List<String> selectedBranches;
  final List<ExamRank> examRanks;
  final List<String> preferredLocations;
  final double annualBudget;

  StudentProfile({
    required this.hscPercentage,
    required this.stream,
    required this.selectedBranches,
    required this.examRanks,
    required this.preferredLocations,
    required this.annualBudget,
  });

  Map<String, dynamic> toJson() => {
        'hsc_percentage': hscPercentage,
        'stream': stream,
        'selected_branches': selectedBranches,
        'exam_ranks': examRanks.map((e) => e.toJson()).toList(),
        'preferred_locations': preferredLocations,
        'annual_budget': annualBudget,
      };
}

class ExamRank {
  final String examName;
  final double rankOrScore;
  final String inputType;

  ExamRank({
    required this.examName,
    required this.rankOrScore,
    required this.inputType,
  });

  Map<String, dynamic> toJson() => {
        'exam_name': examName,
        'rank_or_score': rankOrScore,
        'input_type': inputType,
      };
}
