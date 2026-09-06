import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

class CommunityInsightsWidget extends StatelessWidget {
  final Map<String, dynamic> insights;

  const CommunityInsightsWidget({super.key, required this.insights});

  @override
  Widget build(BuildContext context) {
    final harshTruths = insights['harsh_truths'];

    return Container(
      margin: const EdgeInsets.fromLTRB(18, 14, 18, 0),
      decoration: BoxDecoration(
        color: const Color(0xFFF8F9FF),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: Colors.grey.shade200),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
            decoration: BoxDecoration(
              color: const Color(0xFF3ECFCF).withOpacity(0.1),
              borderRadius: const BorderRadius.only(
                topLeft: Radius.circular(16),
                topRight: Radius.circular(16),
              ),
            ),
            child: Row(
              children: [
                const Icon(Icons.people_rounded, color: Color(0xFF3ECFCF), size: 18),
                const SizedBox(width: 8),
                Text(
                  'Community Insights',
                  style: GoogleFonts.poppins(
                    fontWeight: FontWeight.w700,
                    fontSize: 14,
                    color: const Color(0xFF2D9E9E),
                  ),
                ),
                const Spacer(),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                  decoration: BoxDecoration(
                    color: Colors.orange.withOpacity(0.15),
                    borderRadius: BorderRadius.circular(10),
                  ),
                  child: Text(
                    'Reddit & Quora',
                    style: GoogleFonts.poppins(
                      fontSize: 10,
                      color: Colors.orange[700],
                      fontWeight: FontWeight.w500,
                    ),
                  ),
                ),
              ],
            ),
          ),

          Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              children: [
                _InsightRow(
                  icon: Icons.work_rounded,
                  iconColor: const Color(0xFF4CAF50),
                  title: 'Placements',
                  content: insights['placements'] ?? '',
                ),
                const Divider(height: 20),
                _InsightRow(
                  icon: Icons.home_rounded,
                  iconColor: const Color(0xFF6C63FF),
                  title: 'Hostel & Campus Life',
                  content: insights['hostel_life'] ?? '',
                ),
                const Divider(height: 20),
                _InsightRow(
                  icon: Icons.person_rounded,
                  iconColor: const Color(0xFF3ECFCF),
                  title: 'Faculty Feedback',
                  content: insights['faculty_feedback'] ?? '',
                ),
                const Divider(height: 20),
                _InsightRow(
                  icon: Icons.star_rounded,
                  iconColor: const Color(0xFFFF9800),
                  title: 'General Reviews',
                  content: insights['general_reviews'] ?? '',
                ),
                if (harshTruths != null && harshTruths.toString().isNotEmpty) ...
                [
                  const SizedBox(height: 14),
                  Container(
                    padding: const EdgeInsets.all(14),
                    decoration: BoxDecoration(
                      color: const Color(0xFFF44336).withOpacity(0.06),
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(
                        color: const Color(0xFFF44336).withOpacity(0.3),
                      ),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            const Icon(Icons.warning_amber_rounded,
                                color: Color(0xFFF44336), size: 18),
                            const SizedBox(width: 8),
                            Text(
                              'Harsh Truths',
                              style: GoogleFonts.poppins(
                                fontWeight: FontWeight.w700,
                                fontSize: 13,
                                color: const Color(0xFFF44336),
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 8),
                        Text(
                          harshTruths.toString(),
                          style: GoogleFonts.poppins(
                            fontSize: 12,
                            color: const Color(0xFFB71C1C),
                            height: 1.6,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _InsightRow extends StatelessWidget {
  final IconData icon;
  final Color iconColor;
  final String title;
  final String content;

  const _InsightRow({
    required this.icon,
    required this.iconColor,
    required this.title,
    required this.content,
  });

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          padding: const EdgeInsets.all(7),
          decoration: BoxDecoration(
            color: iconColor.withOpacity(0.1),
            borderRadius: BorderRadius.circular(8),
          ),
          child: Icon(icon, color: iconColor, size: 16),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                title,
                style: GoogleFonts.poppins(
                  fontWeight: FontWeight.w600,
                  fontSize: 12,
                  color: const Color(0xFF2D2D2D),
                ),
              ),
              const SizedBox(height: 3),
              Text(
                content,
                style: GoogleFonts.poppins(
                  fontSize: 12,
                  color: Colors.grey[600],
                  height: 1.5,
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}
