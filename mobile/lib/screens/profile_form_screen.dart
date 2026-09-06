import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:http/http.dart' as http;
import '../utils/constants.dart';
import '../services/constants_service.dart';
import '../models/student_profile.dart';
import 'results_screen.dart';

class ProfileFormScreen extends StatefulWidget {
  const ProfileFormScreen({super.key});

  @override
  State<ProfileFormScreen> createState() => _ProfileFormScreenState();
}

class _ProfileFormScreenState extends State<ProfileFormScreen> {
  final _formKey = GlobalKey<FormState>();
  final _hscController = TextEditingController();
  final _budgetController = TextEditingController();

  String? _selectedStream;
  List<String> _selectedBranches = [];
  List<String> _selectedExams = [];
  List<String> _selectedLocations = [];
  Map<String, TextEditingController> _rankControllers = {};

  bool _isLoading = false;
  bool _constantsLoaded = false;

  List<String> get _availableBranches {
    if (_selectedStream == null) return [];
    final branches = ConstantsService.branchesByStream;
    if (_selectedStream == 'PCMB') {
      return [
        ...(branches['PCM'] ?? []),
        ...(branches['PCB'] ?? []),
      ];
    }
    return branches[_selectedStream!] ?? [];
  }

  List<String> get _availableExams {
    if (_selectedStream == null) return [];
    final exams = ConstantsService.examsByStream;
    if (_selectedStream == 'PCMB') {
      return [
        ...(exams['PCM'] ?? []),
        ...(exams['PCB'] ?? []),
      ];
    }
    return exams[_selectedStream!] ?? [];
  }

  @override
  void initState() {
    super.initState();
    _loadConstants();
  }

  Future<void> _loadConstants() async {
    await ConstantsService.load();
    if (mounted) {
      setState(() => _constantsLoaded = true);
    }
  }

  void _onStreamChanged(String? stream) {
    setState(() {
      _selectedStream = stream;
      _selectedBranches = [];
      _selectedExams = [];
      _rankControllers = {};
    });
  }

  void _onExamToggled(String exam) {
    setState(() {
      if (_selectedExams.contains(exam)) {
        _selectedExams.remove(exam);
        _rankControllers.remove(exam);
      } else {
        _selectedExams.add(exam);
        _rankControllers[exam] = TextEditingController();
      }
    });
  }

  String _getInputLabel(String exam) {
    final type = ConstantsService.examInputTypes[exam] ?? 'rank';
    switch (type) {
      case 'percentile':
        return '$exam Percentile';
      case 'score':
        return '$exam Score';
      default:
        return '$exam Rank';
    }
  }

  Future<void> _submitForm() async {
    if (!_formKey.currentState!.validate()) return;
    if (_selectedStream == null) {
      _showError('Please select your stream.');
      return;
    }
    if (_selectedBranches.isEmpty) {
      _showError('Please select at least one branch.');
      return;
    }
    if (_selectedExams.isEmpty) {
      _showError('Please select at least one entrance exam.');
      return;
    }
    if (_selectedLocations.isEmpty) {
      _showError('Please select at least one preferred location.');
      return;
    }

    for (final exam in _selectedExams) {
      final val = _rankControllers[exam]?.text.trim() ?? '';
      if (val.isEmpty) {
        _showError('Please enter your rank/score for $exam.');
        return;
      }
    }

    setState(() => _isLoading = true);

    final examRanks = _selectedExams.map((exam) {
      return {
        'exam_name': exam,
        'rank_or_score': double.tryParse(_rankControllers[exam]!.text.trim()) ?? 0,
        'input_type': ConstantsService.examInputTypes[exam] ?? 'rank',
      };
    }).toList();

    final profile = {
      'hsc_percentage': double.tryParse(_hscController.text.trim()) ?? 0,
      'stream': _selectedStream,
      'selected_branches': _selectedBranches,
      'exam_ranks': examRanks,
      'preferred_locations': _selectedLocations,
      'annual_budget': double.tryParse(_budgetController.text.trim()) ?? 0,
    };

    try {
      final response = await http.post(
        Uri.parse('$kBaseUrl/recommend/'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(profile),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        final colleges = data['colleges'] as List;
        if (mounted) {
          Navigator.of(context).push(
            MaterialPageRoute(
              builder: (_) => ResultsScreen(colleges: colleges),
            ),
          );
        }
      } else {
        _showError('Failed to fetch recommendations. Please try again.');
      }
    } catch (e) {
      _showError('Could not connect to server. Please check your connection.');
    } finally {
      setState(() => _isLoading = false);
    }
  }

  void _showError(String msg) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(msg, style: GoogleFonts.poppins()),
        backgroundColor: const Color(0xFFF44336),
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      ),
    );
  }

  @override
  void dispose() {
    _hscController.dispose();
    _budgetController.dispose();
    for (final c in _rankControllers.values) {
      c.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF8F9FF),
      appBar: AppBar(
        backgroundColor: const Color(0xFF6C63FF),
        foregroundColor: Colors.white,
        title: Text(
          'Your Profile',
          style: GoogleFonts.poppins(fontWeight: FontWeight.w600, color: Colors.white),
        ),
        centerTitle: true,
        elevation: 0,
      ),
      body: !_constantsLoaded
          ? const Center(child: CircularProgressIndicator())
          : Form(
              key: _formKey,
              child: ListView(
                padding: const EdgeInsets.all(20),
                children: [
                  _SectionHeader(title: '1. HSC Percentage', icon: Icons.percent_rounded),
                  const SizedBox(height: 10),
                  _buildTextField(
                    controller: _hscController,
                    hint: 'e.g. 85.5',
                    label: 'HSC / 12th Percentage',
                    keyboardType: const TextInputType.numberWithOptions(decimal: true),
                    validator: (v) {
                      if (v == null || v.isEmpty) return 'Required';
                      final val = double.tryParse(v);
                      if (val == null || val < 0 || val > 100) return 'Enter a valid percentage (0-100)';
                      return null;
                    },
                  ),

                  const SizedBox(height: 24),
                  _SectionHeader(title: '2. Stream', icon: Icons.menu_book_rounded),
                  const SizedBox(height: 10),
                  _buildStreamSelector(),

                  if (_selectedStream != null) ...[
                    const SizedBox(height: 24),
                    _SectionHeader(title: '3. Preferred Branches', icon: Icons.school_rounded),
                    const SizedBox(height: 4),
                    Text(
                      'Select all that interest you (multiselect)',
                      style: GoogleFonts.poppins(fontSize: 12, color: Colors.grey[600]),
                    ),
                    const SizedBox(height: 10),
                    _buildMultiSelectChips(
                      items: _availableBranches,
                      selected: _selectedBranches,
                      onToggle: (item) {
                        setState(() {
                          if (_selectedBranches.contains(item)) {
                            _selectedBranches.remove(item);
                          } else {
                            _selectedBranches.add(item);
                          }
                        });
                      },
                      color: const Color(0xFF6C63FF),
                    ),

                    const SizedBox(height: 24),
                    _SectionHeader(title: '4. Entrance Exams Given', icon: Icons.assignment_rounded),
                    const SizedBox(height: 4),
                    Text(
                      'Select all exams you have appeared for',
                      style: GoogleFonts.poppins(fontSize: 12, color: Colors.grey[600]),
                    ),
                    const SizedBox(height: 10),
                    _buildMultiSelectChips(
                      items: _availableExams,
                      selected: _selectedExams,
                      onToggle: _onExamToggled,
                      color: const Color(0xFF3ECFCF),
                    ),

                    if (_selectedExams.isNotEmpty) ...[
                      const SizedBox(height: 24),
                      _SectionHeader(title: '5. Your Ranks / Scores', icon: Icons.leaderboard_rounded),
                      const SizedBox(height: 10),
                      ..._selectedExams.map((exam) => Padding(
                        padding: const EdgeInsets.only(bottom: 14),
                        child: _buildTextField(
                          controller: _rankControllers[exam]!,
                          hint: ConstantsService.examInputTypes[exam] == 'percentile'
                              ? 'e.g. 95.4'
                              : ConstantsService.examInputTypes[exam] == 'score'
                                  ? 'e.g. 320'
                                  : 'e.g. 15000',
                          label: _getInputLabel(exam),
                          keyboardType: const TextInputType.numberWithOptions(decimal: true),
                          validator: (v) {
                            if (v == null || v.isEmpty) return 'Required';
                            if (double.tryParse(v) == null) return 'Enter a valid number';
                            return null;
                          },
                        ),
                      )),
                    ],
                  ],

                  const SizedBox(height: 24),
                  _SectionHeader(title: '6. Preferred Locations', icon: Icons.location_on_rounded),
                  const SizedBox(height: 4),
                  Text(
                    'Select states where you want to study',
                    style: GoogleFonts.poppins(fontSize: 12, color: Colors.grey[600]),
                  ),
                  const SizedBox(height: 10),
                  _buildMultiSelectChips(
                    items: ConstantsService.indianStates,
                    selected: _selectedLocations,
                    onToggle: (item) {
                      setState(() {
                        if (_selectedLocations.contains(item)) {
                          _selectedLocations.remove(item);
                        } else {
                          _selectedLocations.add(item);
                        }
                      });
                    },
                    color: const Color(0xFFFF6584),
                  ),

                  const SizedBox(height: 24),
                  _SectionHeader(title: '7. Annual Budget', icon: Icons.currency_rupee_rounded),
                  const SizedBox(height: 10),
                  _buildTextField(
                    controller: _budgetController,
                    hint: 'e.g. 150000',
                    label: 'Annual Budget in ₹',
                    keyboardType: TextInputType.number,
                    validator: (v) {
                      if (v == null || v.isEmpty) return 'Required';
                      final val = double.tryParse(v);
                      if (val == null || val <= 0) return 'Enter a valid budget';
                      return null;
                    },
                    prefix: const Text('₹ ', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                  ),

                  const SizedBox(height: 36),
                  SizedBox(
                    width: double.infinity,
                    height: 58,
                    child: ElevatedButton(
                      onPressed: _isLoading ? null : _submitForm,
                      style: ElevatedButton.styleFrom(
                        backgroundColor: const Color(0xFF6C63FF),
                        foregroundColor: Colors.white,
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(18),
                        ),
                        elevation: 6,
                      ),
                      child: _isLoading
                          ? const CircularProgressIndicator(color: Colors.white)
                          : Row(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                Text(
                                  'Find My Colleges',
                                  style: GoogleFonts.poppins(
                                    fontSize: 17,
                                    fontWeight: FontWeight.w700,
                                  ),
                                ),
                                const SizedBox(width: 10),
                                const Icon(Icons.search_rounded, size: 22),
                              ],
                            ),
                    ),
                  ),
                  const SizedBox(height: 30),
                ],
              ),
            ),
    );
  }

  Widget _buildStreamSelector() {
    return Wrap(
      spacing: 10,
      runSpacing: 10,
      children: kStreams.map((stream) {
        final isSelected = _selectedStream == stream;
        return GestureDetector(
          onTap: () => _onStreamChanged(stream),
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 200),
            padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
            decoration: BoxDecoration(
              color: isSelected ? const Color(0xFF6C63FF) : Colors.white,
              borderRadius: BorderRadius.circular(14),
              border: Border.all(
                color: isSelected ? const Color(0xFF6C63FF) : Colors.grey.shade300,
                width: 2,
              ),
              boxShadow: isSelected
                  ? [BoxShadow(color: const Color(0xFF6C63FF).withOpacity(0.3), blurRadius: 8, offset: const Offset(0, 4))]
                  : [],
            ),
            child: Text(
              stream,
              style: GoogleFonts.poppins(
                fontWeight: FontWeight.w600,
                color: isSelected ? Colors.white : Colors.grey[700],
                fontSize: 14,
              ),
            ),
          ),
        );
      }).toList(),
    );
  }

  Widget _buildMultiSelectChips({
    required List<String> items,
    required List<String> selected,
    required Function(String) onToggle,
    required Color color,
  }) {
    return Wrap(
      spacing: 8,
      runSpacing: 8,
      children: items.map((item) {
        final isSelected = selected.contains(item);
        return GestureDetector(
          onTap: () => onToggle(item),
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 200),
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
            decoration: BoxDecoration(
              color: isSelected ? color : Colors.white,
              borderRadius: BorderRadius.circular(30),
              border: Border.all(
                color: isSelected ? color : Colors.grey.shade300,
              ),
              boxShadow: isSelected
                  ? [BoxShadow(color: color.withOpacity(0.3), blurRadius: 6, offset: const Offset(0, 3))]
                  : [],
            ),
            child: Text(
              item,
              style: GoogleFonts.poppins(
                fontSize: 12,
                fontWeight: FontWeight.w500,
                color: isSelected ? Colors.white : Colors.grey[700],
              ),
            ),
          ),
        );
      }).toList(),
    );
  }

  Widget _buildTextField({
    required TextEditingController controller,
    required String hint,
    required String label,
    TextInputType? keyboardType,
    String? Function(String?)? validator,
    Widget? prefix,
  }) {
    return TextFormField(
      controller: controller,
      keyboardType: keyboardType,
      validator: validator,
      style: GoogleFonts.poppins(fontSize: 15),
      decoration: InputDecoration(
        labelText: label,
        hintText: hint,
        prefixIcon: prefix != null
            ? Padding(padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 14), child: prefix)
            : null,
        labelStyle: GoogleFonts.poppins(color: Colors.grey[600], fontSize: 14),
        hintStyle: GoogleFonts.poppins(color: Colors.grey[400], fontSize: 14),
        filled: true,
        fillColor: Colors.white,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: BorderSide(color: Colors.grey.shade300),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: BorderSide(color: Colors.grey.shade300),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: const BorderSide(color: Color(0xFF6C63FF), width: 2),
        ),
        errorBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: const BorderSide(color: Color(0xFFF44336)),
        ),
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
      ),
    );
  }
}

class _SectionHeader extends StatelessWidget {
  final String title;
  final IconData icon;

  const _SectionHeader({required this.title, required this.icon});

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Container(
          padding: const EdgeInsets.all(8),
          decoration: BoxDecoration(
            color: const Color(0xFF6C63FF).withOpacity(0.1),
            borderRadius: BorderRadius.circular(10),
          ),
          child: Icon(icon, color: const Color(0xFF6C63FF), size: 20),
        ),
        const SizedBox(width: 12),
        Text(
          title,
          style: GoogleFonts.poppins(
            fontSize: 16,
            fontWeight: FontWeight.w700,
            color: const Color(0xFF2D2D2D),
          ),
        ),
      ],
    );
  }
}
