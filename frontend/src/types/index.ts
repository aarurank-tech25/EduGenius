export type UserRole = "student" | "instructor" | "admin";

export interface StudentProfile {
  skill_level: string;
  learning_goals: string;
  interests: string;
  preferred_pace: string;
  bio: string;
}

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
  student_profile?: StudentProfile | null;
}

export interface Lesson {
  id: number;
  module_id: number;
  title: string;
  content: string;
  video_url: string;
  resource_url: string;
  duration_minutes: number;
  order_index: number;
}

export interface Module {
  id: number;
  course_id: number;
  title: string;
  description: string;
  order_index: number;
  lessons: Lesson[];
}

export interface Course {
  id: number;
  title: string;
  description: string;
  category: string;
  level: string;
  tags: string;
  estimated_hours: number;
  is_published: boolean;
  instructor_id: number;
  created_at: string;
  modules: Module[];
}

export interface Enrollment {
  id: number;
  student_id: number;
  course_id: number;
  progress_percent: number;
  enrolled_at: string;
  course?: Course;
}

export interface Question {
  id: number;
  assessment_id: number;
  prompt: string;
  topic: string;
  option_a: string;
  option_b: string;
  option_c: string;
  option_d: string;
}

export interface Assessment {
  id: number;
  title: string;
  description: string;
  topic: string;
  difficulty: string;
  is_initial: boolean;
  course_id: number | null;
  created_at: string;
  questions: Question[];
}

export interface AssessmentResult {
  id: number;
  student_id: number;
  assessment_id: number;
  score_percent: number;
  correct_count: number;
  total_questions: number;
  weak_topics: string;
  strong_topics: string;
  submitted_at: string;
}

export interface LearningPathItem {
  id: number;
  topic: string;
  level: string;
  course_id: number | null;
  reason: string;
  status: "pending" | "in_progress" | "completed";
  order_index: number;
}

export interface LearningPath {
  id: number;
  student_id: number;
  title: string;
  target_level: string;
  status: string;
  items: LearningPathItem[];
}

export interface Recommendation {
  id: number;
  student_id: number;
  course_id: number;
  score: number;
  reason: string;
  course?: Course;
}

export interface AIMessage {
  id: number;
  role: "user" | "assistant";
  content: string;
  provider: string;
  created_at: string;
}

export interface AIConversation {
  id: number;
  title: string;
  topic: string;
  created_at: string;
  updated_at: string;
  messages: AIMessage[];
}

export interface StudentAnalytics {
  enrolled_courses: number;
  completed_lessons: number;
  total_study_minutes: number;
  average_assessment_score: number;
  average_course_progress: number;
  weak_topics: string[];
  strong_topics: string[];
  assessment_history: { id: number; score_percent: number; submitted_at: string }[];
  skills: { name: string; proficiency_score: number; level: string }[];
}
