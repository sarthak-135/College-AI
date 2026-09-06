import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import '../utils/constants.dart';

class ConstantsService {
  static Map<String, List<String>> _branchesByStream = kBranchesByStream;
  static Map<String, List<String>> _examsByStream = kExamsByStream;
  static Map<String, String> _examInputTypes = kExamInputType;
  static List<String> _indianStates = kIndianStates;
  static bool _loaded = false;

  static Map<String, List<String>> get branchesByStream => _branchesByStream;
  static Map<String, List<String>> get examsByStream => _examsByStream;
  static Map<String, String> get examInputTypes => _examInputTypes;
  static List<String> get indianStates => _indianStates;

  static Future<void> load() async {
    if (_loaded) return;
    try {
      final response = await http.get(
        Uri.parse('$kBaseUrl/constants'),
        headers: {'Content-Type': 'application/json'},
      );
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        _branchesByStream = _toMapStringList(data['branches_by_stream']);
        _examsByStream = _toMapStringList(data['exams_by_stream']);
        _examInputTypes = _toMapStringString(data['exam_input_types']);
        _indianStates = List<String>.from(data['indian_states'] ?? kIndianStates);
        _loaded = true;
      }
    } catch (_) {
      // Use defaults if backend not reachable
    }
  }

  static Map<String, List<String>> _toMapStringList(dynamic data) {
    final map = <String, List<String>>{};
    if (data is Map) {
      data.forEach((key, value) {
        map[key.toString()] = List<String>.from(value as List);
      });
    }
    return map;
  }

  static Map<String, String> _toMapStringString(dynamic data) {
    final map = <String, String>{};
    if (data is Map) {
      data.forEach((key, value) {
        map[key.toString()] = value.toString();
      });
    }
    return map;
  }
}
