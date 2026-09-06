import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:url_launcher/url_launcher.dart';
import '../widgets/college_card.dart';

class ResultsScreen extends StatefulWidget {
  final List<dynamic> colleges;

  const ResultsScreen({super.key, required this.colleges});

  @override
  State<ResultsScreen> createState() => _ResultsScreenState();
}

class _ResultsScreenState extends State<ResultsScreen> {
  String _sortBy = 'match';

  List<dynamic> get _sortedColleges {
    final list = List<dynamic>.from(widget.colleges);
    if (_sortBy == 'match') {
      list.sort((a, b) => (b['match_score'] ?? 0).compareTo(a['match_score'] ?? 0));
    } else if (_sortBy == 'fees_low') {
      list.sort((a, b) => (a['annual_fees'] ?? 0).compareTo(b['annual_fees'] ?? 0));
    } else if (_sortBy == 'fees_high') {
      list.sort((a, b) => (b['annual_fees'] ?? 0).compareTo(a['annual_fees'] ?? 0));
    } else if (_sortBy == 'ranking') {
      list.sort((a, b) => (a['ranking'] ?? 999).compareTo(b['ranking'] ?? 999));
    }
    return list;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF8F9FF),
      appBar: AppBar(
        backgroundColor: const Color(0xFF6C63FF),
        foregroundColor: Colors.white,
        title: Text(
          'Your College Matches',
          style: GoogleFonts.poppins(fontWeight: FontWeight.w600, color: Colors.white),
        ),
        centerTitle: true,
        elevation: 0,
        actions: [
          PopupMenuButton<String>(
            icon: const Icon(Icons.sort_rounded, color: Colors.white),
            onSelected: (val) => setState(() => _sortBy = val),
            itemBuilder: (_) => [
              PopupMenuItem(value: 'match', child: Text('Best Match', style: GoogleFonts.poppins())),
              PopupMenuItem(value: 'fees_low', child: Text('Fees: Low to High', style: GoogleFonts.poppins())),
              PopupMenuItem(value: 'fees_high', child: Text('Fees: High to Low', style: GoogleFonts.poppins())),
              PopupMenuItem(value: 'ranking', child: Text('By Ranking', style: GoogleFonts.poppins())),
            ],
          ),
        ],
      ),
      body: widget.colleges.isEmpty
          ? _buildEmpty()
          : Column(
              children: [
                _buildHeader(),
                Expanded(
                  child: ListView.builder(
                    padding: const EdgeInsets.all(16),
                    itemCount: _sortedColleges.length,
                    itemBuilder: (context, index) {
                      return CollegeCard(
                        college: _sortedColleges[index],
                        rank: index + 1,
                      );
                    },
                  ),
                ),
              ],
            ),
    );
  }

  Widget _buildHeader() {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
      decoration: const BoxDecoration(
        color: Color(0xFF6C63FF),
        borderRadius: BorderRadius.only(
          bottomLeft: Radius.circular(24),
          bottomRight: Radius.circular(24),
        ),
      ),
      child: Row(
        children: [
          const Icon(Icons.check_circle_rounded, color: Colors.white, size: 20),
          const SizedBox(width: 8),
          Text(
            '${widget.colleges.length} colleges found for your profile',
            style: GoogleFonts.poppins(
              color: Colors.white,
              fontWeight: FontWeight.w500,
              fontSize: 13,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildEmpty() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          const Icon(Icons.search_off_rounded, size: 80, color: Colors.grey),
          const SizedBox(height: 16),
          Text(
            'No colleges found',
            style: GoogleFonts.poppins(fontSize: 20, fontWeight: FontWeight.w600, color: Colors.grey[700]),
          ),
          const SizedBox(height: 8),
          Text(
            'Try adjusting your filters or budget',
            style: GoogleFonts.poppins(fontSize: 14, color: Colors.grey[500]),
          ),
        ],
      ),
    );
  }
}
