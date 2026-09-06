import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/college.dart';
import '../models/student_profile.dart';
import '../utils/constants.dart';

class ApiService {
  static Future<List<College>> getRecommendations(StudentProfile profile) async {
    final response = await http.post(
      Uri.parse('$kBaseUrl/recommend/'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode(profile.toJson()),
    );
    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      final list = data['colleges'] as List;
      return list.map((c) => College.fromJson(c)).toList();
    } else {
      throw Exception('Failed to fetch recommendations');
    }
  }

  static Future<List<College>> getAllColleges() async {
    final response = await http.get(Uri.parse('$kBaseUrl/colleges/'));
    if (response.statusCode == 200) {
      final list = jsonDecode(response.body) as List;
      return list.map((c) => College.fromJson(c)).toList();
    } else {
      throw Exception('Failed to fetch colleges');
    }
  }

  static Future<College> getCollegeById(int id) async {
    final response = await http.get(Uri.parse('$kBaseUrl/colleges/$id'));
    if (response.statusCode == 200) {
      return College.fromJson(jsonDecode(response.body));
    } else {
      throw Exception('College not found');
    }
  }
}
