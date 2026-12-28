import java.io.*;

public class Main {
    static boolean isPalindrome(String text) {
        //@ init
        int left = 0, right = text.length() - 1;
        //@ loop
        while (left < right) {
            //@ skip-left
            if (!Character.isLetterOrDigit(text.charAt(left))) {
                left++;
            //@ skip-right
            } else if (!Character.isLetterOrDigit(text.charAt(right))) {
                right--;
            //@ mismatch
            } else if (Character.toLowerCase(text.charAt(left))
                    != Character.toLowerCase(text.charAt(right))) {
                return false;
            //@ match
            } else {
                left++;
                right--;
            }
        //@ -
        }
        //@ done
        return true;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String text = in.readLine();
        System.out.println(isPalindrome(text));
    //@ -
    }
}
