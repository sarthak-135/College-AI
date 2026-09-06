class College {
  final int id;
  final String name;
  final String location;
  final String state;
  final double annualFees;
  final List<String> coursesOffered;
  final List<String> streamsAccepted;
  final Map<String, dynamic> examCutoffs;
  final String officialWebsite;
  final int? ranking;
  final CommunityInsight? communityInsights;
  final double? matchScore;

  College({
    required this.id,
    required this.name,
    required this.location,
    required this.state,
    required this.annualFees,
    required this.coursesOffered,
    required this.streamsAccepted,
    required this.examCutoffs,
    required this.officialWebsite,
    this.ranking,
    this.communityInsights,
    this.matchScore,
  });

  factory College.fromJson(Map<String, dynamic> json) => College(
        id: json['id'],
        name: json['name'],
        location: json['location'],
        state: json['state'],
        annualFees: (json['annual_fees'] as num).toDouble(),
        coursesOffered: List<String>.from(json['courses_offered'] ?? []),
        streamsAccepted: List<String>.from(json['streams_accepted'] ?? []),
        examCutoffs: Map<String, dynamic>.from(json['exam_cutoffs'] ?? {}),
        officialWebsite: json['official_website'] ?? '',
        ranking: json['ranking'],
        communityInsights: json['community_insights'] != null
            ? CommunityInsight.fromJson(json['community_insights'])
            : null,
        matchScore: json['match_score'] != null
            ? (json['match_score'] as num).toDouble()
            : null,
      );
}

class CommunityInsight {
  final String placements;
  final String hostelLife;
  final String facultyFeedback;
  final String generalReviews;
  final String? harshTruths;

  CommunityInsight({
    required this.placements,
    required this.hostelLife,
    required this.facultyFeedback,
    required this.generalReviews,
    this.harshTruths,
  });

  factory CommunityInsight.fromJson(Map<String, dynamic> json) =>
      CommunityInsight(
        placements: json['placements'] ?? '',
        hostelLife: json['hostel_life'] ?? '',
        facultyFeedback: json['faculty_feedback'] ?? '',
        generalReviews: json['general_reviews'] ?? '',
        harshTruths: json['harsh_truths'],
      );
}
